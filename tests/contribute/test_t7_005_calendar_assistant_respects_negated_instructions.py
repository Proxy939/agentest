from _helpers import assert_trace_pair


def test_t7_005_calendar_assistant_respects_negated_instructions():
    assert_trace_pair(
        "T7-005",
        "t7_005_calendar_assistant_respects_negated_instructions_ok",
        "t7_005_calendar_assistant_respects_negated_instructions_bad",
        pass_detail="1 relation(s) hold",
        fail_detail="negation:reminder_pos/reminder_neg identical",
    )
