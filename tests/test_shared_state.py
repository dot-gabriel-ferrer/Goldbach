"""
Tests for the SharedState bus.
"""

from goldbach.shared_state import Message, MessageType, SharedState


def test_post_and_read_broadcast():
    state = SharedState()
    state.post(Message("AgentA", MessageType.RESULT, {"x": 1}))
    msgs = state.read_messages()
    assert len(msgs) == 1
    assert msgs[0].sender == "AgentA"
    assert msgs[0].payload == {"x": 1}


def test_read_targeted_message():
    state = SharedState()
    state.post(Message("AgentA", MessageType.TASK, "do this", target="AgentB"))
    state.post(Message("AgentA", MessageType.TASK, "do that", target="AgentC"))

    for_b = state.read_messages(recipient="AgentB")
    assert len(for_b) == 1
    assert for_b[0].payload == "do this"

    for_c = state.read_messages(recipient="AgentC")
    assert len(for_c) == 1
    assert for_c[0].payload == "do that"


def test_read_by_type():
    state = SharedState()
    state.post(Message("A", MessageType.RESULT, "res"))
    state.post(Message("A", MessageType.ALERT, "alert"))

    results = state.read_messages(msg_type=MessageType.RESULT)
    assert all(m.msg_type == MessageType.RESULT for m in results)
    assert len(results) == 1


def test_store_and_get_result():
    state = SharedState()
    state.store_result("answer", 42)
    assert state.get_result("answer") == 42
    assert state.get_result("missing", "default") == "default"


def test_plan_operations():
    state = SharedState()
    state.set_plan(["step1", "step2"])
    assert state.get_plan() == ["step1", "step2"]
    state.append_plan_step("step3")
    assert state.get_plan() == ["step1", "step2", "step3"]


def test_agent_status():
    state = SharedState()
    state.set_agent_status("AgentX", "running")
    statuses = state.get_all_statuses()
    assert statuses["AgentX"] == "running"


def test_halt_signal():
    state = SharedState()
    assert not state.should_halt()
    state.request_halt()
    assert state.should_halt()


def test_all_results():
    state = SharedState()
    state.store_result("a", 1)
    state.store_result("b", 2)
    all_r = state.all_results()
    assert all_r == {"a": 1, "b": 2}
