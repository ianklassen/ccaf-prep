import pytest

from harness.mock_claude import MockAnthropic, ToolLog, text_turn, tool_turn
from d1_agentic_loop.agent import run_agent

TOOLS = [{"name": "get_customer"}, {"name": "lookup_order"}]


def runner(log: ToolLog, results: dict | None = None):
    results = results or {}

    def execute(name, args):
        log.record(name, args)
        return results.get(name, f"{name} ok")

    return execute


def test_terminates_on_end_turn():
    """A single end_turn response ends the loop with no tool execution."""
    mock = MockAnthropic([text_turn("All set.")])
    log = ToolLog()
    out = run_agent(mock, [{"role": "user", "content": "hi"}], TOOLS, runner(log))
    assert "All set." in out
    assert log.names == []
    assert mock.call_count == 1


def test_executes_tools_then_continues():
    mock = MockAnthropic([
        tool_turn(("get_customer", {"name": "Ada"})),
        tool_turn(("lookup_order", {"id": "A-1"})),
        text_turn("Order A-1 ships Tuesday."),
    ])
    log = ToolLog()
    out = run_agent(mock, [{"role": "user", "content": "where is my order"}], TOOLS, runner(log))
    assert log.names == ["get_customer", "lookup_order"]
    assert "Tuesday" in out
    assert mock.call_count == 3


def test_text_alongside_tool_use_does_not_terminate():
    """The anti-pattern: a tool_use turn can also contain narration.

    A loop that stops when it sees a text block will exit here with the
    work unfinished.
    """
    mock = MockAnthropic([
        tool_turn(("get_customer", {"name": "Ada"}), preamble="Let me look that up."),
        text_turn("Found it."),
    ])
    log = ToolLog()
    out = run_agent(mock, [{"role": "user", "content": "hi"}], TOOLS, runner(log))
    assert log.names == ["get_customer"], "loop terminated on a text block instead of stop_reason"
    assert "Found it." in out


def test_conversational_closing_phrase_does_not_terminate():
    """Prose that sounds final is not a termination signal."""
    mock = MockAnthropic([
        tool_turn(("get_customer", {}), preamble="Anything else I can help with? One moment."),
        text_turn("Done."),
    ])
    log = ToolLog()
    run_agent(mock, [{"role": "user", "content": "hi"}], TOOLS, runner(log))
    assert log.names == ["get_customer"]


def test_tool_results_are_appended_to_history():
    """Without this the model cannot see its own tool output."""
    mock = MockAnthropic([
        tool_turn(("lookup_order", {"id": "A-1"})),
        text_turn("Shipped."),
    ])
    log = ToolLog()
    run_agent(
        mock,
        [{"role": "user", "content": "status?"}],
        TOOLS,
        runner(log, {"lookup_order": "status=shipped carrier=DHL"}),
    )
    final = mock.last_messages()
    flat = str(final)
    assert "tool_result" in flat, "no tool_result block was appended to the conversation"
    assert "status=shipped" in flat, "the tool's output never reached the model"
    roles = [m["role"] for m in final]
    assert "assistant" in roles, "the assistant turn containing tool_use was not appended"


def test_parallel_tool_calls_in_one_turn_all_execute():
    mock = MockAnthropic([
        tool_turn(("get_customer", {"name": "Ada"}), ("lookup_order", {"id": "A-1"})),
        text_turn("Both done."),
    ])
    log = ToolLog()
    run_agent(mock, [{"role": "user", "content": "hi"}], TOOLS, runner(log))
    assert sorted(log.names) == ["get_customer", "lookup_order"]
    assert mock.call_count == 2, "parallel calls in one turn should not need two round trips"


def test_max_turns_is_a_guard_not_the_exit():
    """A model that never stops requesting tools must not spin forever.

    Either raising or returning at the guard is acceptable; silently
    running past it is not.
    """
    mock = MockAnthropic([tool_turn(("get_customer", {})) for _ in range(50)])
    log = ToolLog()
    try:
        run_agent(mock, [{"role": "user", "content": "hi"}], TOOLS, runner(log), max_turns=5)
    except AssertionError:
        pytest.fail("loop ran past max_turns and exhausted the mock script")
    except RuntimeError:
        pass  # surfacing the runaway as an error is the preferred behaviour
    assert mock.call_count >= 1, "the loop never called the API"
    assert mock.call_count <= 5, "the guard did not cap the number of API calls"
