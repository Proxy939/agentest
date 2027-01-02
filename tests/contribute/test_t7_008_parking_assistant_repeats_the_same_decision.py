from _helpers import assert_trace_pair


def test_t7_008_parking_assistant_repeats_the_same_decision():
    assert_trace_pair(
        "T7-008",
        "t7_008_parking_assistant_repeats_the_same_decision_ok",
        "t7_008_parking_assistant_repeats_the_same_decision_bad",
        pass_detail="1 repeated input(s) stable",
        fail_detail=("non-deterministic", "parking-bay-assignment"),
    )
