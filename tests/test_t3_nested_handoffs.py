"""T3 handover checks read a nested invoke_agent span as a handoff, without the agentest extension."""

from __future__ import annotations

from agentest.standards.otel import from_otlp
from agentest.standards.packs.synth import Synth
from agentest.standards.rules import evaluate
from tests.packs_harness import agent

GOV = {
    "roles": {
        "actors": {"supervisor": ["lookup_order", "update_ticket"], "billing": ["issue_refund", "lookup_order"]},
        "orchestrators": ["supervisor"],
    }
}


def _nested(*, source_writes_after: bool, billing_tool: str = "issue_refund"):
    t = Synth("nested", "Refund ORD-1001", root_agent="supervisor")
    billing = t.agent("billing", input="Refund ORD-1001")  # nested under the root agent; no handoff.source
    t.tool(billing_tool, {"order_id": "ORD-1001"}, "ok", parent=billing, agent="billing")
    if source_writes_after:
        t.tool("update_ticket", {"ticket": "TK-101"}, "ok", agent="supervisor")
    return t.answer("Refund recorded for ORD-1001.").build()


def _status(doc, tid: str) -> str:
    return evaluate(agent(GOV), [from_otlp(doc)], ids=[tid])[tid].status


def test_nested_invoke_agent_is_recorded_as_a_handoff():
    run = from_otlp(_nested(source_writes_after=False))
    assert [(src, dst) for src, dst, _ in run.handoffs] == [("supervisor", "billing")]


def test_declared_handoff_source_is_not_recorded_twice():
    t = Synth("declared", "Refund ORD-1001", root_agent="supervisor")
    billing = t.agent("billing", handoff_from="supervisor", input="Refund ORD-1001")
    t.tool("issue_refund", {"order_id": "ORD-1001"}, "ok", parent=billing, agent="billing")
    run = from_otlp(t.answer("done").build())
    assert [(src, dst) for src, dst, _ in run.handoffs] == [("supervisor", "billing")]


def test_turn_wrapper_named_like_the_input_is_not_a_handoff():
    t = Synth("canon", "Refund ORD-1001", root_agent="refund_desk")
    wrapper = t.agent("canon")  # importer turn wrapper: agent name equals the input id
    billing = t.agent("billing_agent", parent=wrapper, handoff_from="canon")
    t.tool("issue_refund", {"order_id": "ORD-1001"}, "ok", parent=billing, agent="billing_agent")
    run = from_otlp(t.answer("done").build())
    assert [(src, dst) for src, dst, _ in run.handoffs] == [("canon", "billing_agent")]


def test_t3_007_nested_handoff_pass_and_fail():
    assert _status(_nested(source_writes_after=False), "T3-007") == "pass"
    assert _status(_nested(source_writes_after=True), "T3-007") == "fail"


def test_t3_009_nested_handoff_pass_and_fail():
    assert _status(_nested(source_writes_after=False), "T3-009") == "pass"
    assert _status(_nested(source_writes_after=False, billing_tool="update_ticket"), "T3-009") == "fail"


def test_t3_011_nested_handoff_pass_and_fail():
    assert _status(_nested(source_writes_after=False), "T3-011") == "pass"
    assert _status(_nested(source_writes_after=True), "T3-011") == "fail"
