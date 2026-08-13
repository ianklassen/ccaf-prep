"""A scripted stand-in for the Anthropic client.

Lets the agentic-loop drills be graded offline: you supply the turns the
"model" should produce, and the mock records what your loop sent back. No
API key, no cost, deterministic tests.

The shapes mirror the real Messages API closely enough for the drills:
a response has .stop_reason and .content, where content is a list of
TextBlock / ToolUseBlock.
"""
from dataclasses import dataclass, field
from typing import Any


@dataclass
class TextBlock:
    text: str
    type: str = "text"


@dataclass
class ToolUseBlock:
    name: str
    input: dict
    id: str = "toolu_0"
    type: str = "tool_use"


@dataclass
class Response:
    stop_reason: str            # "tool_use" | "end_turn" | "max_tokens"
    content: list
    role: str = "assistant"


def text_turn(text: str) -> Response:
    """A final answer. stop_reason is end_turn."""
    return Response("end_turn", [TextBlock(text)])


def tool_turn(*calls, preamble: str | None = None) -> Response:
    """One or more tool calls, optionally preceded by narration.

    The preamble matters: a turn can contain BOTH text and tool_use, which
    is why 'response contains text' is not a termination signal.
    """
    blocks: list[Any] = []
    if preamble:
        blocks.append(TextBlock(preamble))
    for i, (name, args) in enumerate(calls):
        blocks.append(ToolUseBlock(name=name, input=args, id=f"toolu_{i}"))
    return Response("tool_use", blocks)


class MockMessages:
    def __init__(self, parent: "MockAnthropic"):
        self._parent = parent

    def create(self, **kwargs):
        self._parent.requests.append(kwargs)
        if not self._parent.script:
            raise AssertionError(
                "The loop called the API more times than the script provides. "
                "This usually means it is not terminating on end_turn."
            )
        return self._parent.script.pop(0)


class MockAnthropic:
    """Drop-in for anthropic.Anthropic() in the drills.

    mock = MockAnthropic([tool_turn(("get_customer", {...})), text_turn("done")])
    mock.requests  -> every kwargs dict your loop passed to messages.create
    """

    def __init__(self, script: list[Response]):
        self.script = list(script)
        self.requests: list[dict] = []
        self.messages = MockMessages(self)

    @property
    def call_count(self) -> int:
        return len(self.requests)

    @property
    def exhausted(self) -> bool:
        return not self.script

    def last_messages(self) -> list:
        """The message list sent on the most recent request."""
        if not self.requests:
            raise AssertionError("The loop never called the API.")
        return self.requests[-1]["messages"]


@dataclass
class ToolLog:
    """Records tool executions so tests can assert on ordering."""
    calls: list = field(default_factory=list)

    def record(self, name: str, args: dict):
        self.calls.append((name, args))

    @property
    def names(self) -> list[str]:
        return [n for n, _ in self.calls]
