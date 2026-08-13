"""A scripted stand-in for the Task tool and the subagent runtime.

The design point: **context isolation is mechanical here, not asserted.**
A subagent behaviour is a plain function of one argument — the prompt
string the coordinator built. It has no access to the coordinator's
history, no ambient state, no reference to what other subagents
returned. So a coordinator that forgets to pass prior findings forward
doesn't fail a style check; the subagent genuinely cannot see them and
produces the wrong answer, exactly as it would in production.

Everything the runtime observes is recorded so tests can assert on
orchestration shape:

    runtime.turns        list of spawn batches; a batch with 2+ calls is
                         one coordinator response emitting parallel Tasks
    runtime.prompts      agent name -> every prompt it was ever handed
    runtime.callers      who invoked Task each time (hub-and-spoke check)
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable


class TaskToolUnavailable(RuntimeError):
    """Raised when an agent tries to spawn without "Task" in allowed_tools."""


@dataclass
class AgentDefinition:
    """Configuration for one agent in the system."""
    name: str
    description: str = ""
    system_prompt: str = ""
    allowed_tools: list[str] = field(default_factory=list)

    def can_spawn(self) -> bool:
        return "Task" in self.allowed_tools


@dataclass
class TaskCall:
    """One Task tool invocation.

    `prompt` is the ENTIRE context the subagent will see. There is no
    second channel.
    """
    agent: str
    prompt: str


@dataclass
class SubagentResult:
    agent: str
    ok: bool
    output: Any = None
    error: dict | None = None
    attempted: str | None = None
    partial: list = field(default_factory=list)


class TaskRuntime:
    """Executes Task calls against scripted subagent behaviours.

    behaviours: agent name -> callable taking ONLY the prompt string.
    failures:   agent name -> dict describing a simulated failure. When
                a `rounds` key is present the failure applies only to
                that many invocations, so recovery can be exercised.
    """

    def __init__(
        self,
        agents: dict[str, AgentDefinition],
        behaviours: dict[str, Callable[[str], Any]],
        failures: dict[str, dict] | None = None,
    ):
        self.agents = agents
        self.behaviours = behaviours
        self.failures = dict(failures or {})
        self.turns: list[list[TaskCall]] = []
        self.prompts: dict[str, list[str]] = {}
        self.callers: list[str] = []
        self._invocations: dict[str, int] = {}

    # -- spawning --------------------------------------------------------

    def spawn(self, caller: AgentDefinition, calls: list[TaskCall]) -> list[SubagentResult]:
        """Emit one or more Task calls in a single coordinator response.

        Passing several calls at once is what parallel subagent execution
        looks like: one response, many Tasks. Calling spawn() repeatedly
        is sequential and shows up as separate turns.
        """
        if not caller.can_spawn():
            raise TaskToolUnavailable(
                f"{caller.name!r} tried to spawn a subagent but its allowed_tools is "
                f"{caller.allowed_tools!r}. Spawning goes through the Task tool, so "
                f'"Task" has to be in that list.'
            )
        if not calls:
            return []

        self.turns.append(list(calls))
        self.callers.append(caller.name)

        results = []
        for call in calls:
            self.prompts.setdefault(call.agent, []).append(call.prompt)
            self._invocations[call.agent] = self._invocations.get(call.agent, 0) + 1
            results.append(self._execute(call))
        return results

    def _execute(self, call: TaskCall) -> SubagentResult:
        failure = self.failures.get(call.agent)
        if failure is not None:
            rounds = failure.get("rounds")
            if rounds is None or self._invocations[call.agent] <= rounds:
                return SubagentResult(
                    agent=call.agent,
                    ok=False,
                    error={
                        "failureType": failure.get("failureType", "timeout"),
                        "message": failure.get("message", "subagent timed out"),
                        "isRetryable": failure.get("isRetryable", True),
                    },
                    attempted=call.prompt[:200],
                    partial=list(failure.get("partial", [])),
                )

        behaviour = self.behaviours.get(call.agent)
        if behaviour is None:
            raise KeyError(f"no scripted behaviour for subagent {call.agent!r}")
        return SubagentResult(agent=call.agent, ok=True, output=behaviour(call.prompt),
                              attempted=call.prompt[:200])

    # -- observations ----------------------------------------------------

    @property
    def spawn_turns(self) -> int:
        """Number of coordinator responses that emitted Task calls."""
        return len(self.turns)

    @property
    def spawned(self) -> list[str]:
        """Every agent invoked, in order."""
        return [c.agent for turn in self.turns for c in turn]

    def turn_index_of(self, agent: str) -> int:
        """Index of the first turn that spawned `agent`; -1 if never."""
        for i, turn in enumerate(self.turns):
            if any(c.agent == agent for c in turn):
                return i
        return -1

    def invocations(self, agent: str) -> int:
        return self._invocations.get(agent, 0)

    def prompt_for(self, agent: str, nth: int = 0) -> str:
        seen = self.prompts.get(agent, [])
        if len(seen) <= nth:
            raise AssertionError(
                f"{agent!r} was invoked {len(seen)} time(s); no prompt #{nth}."
            )
        return seen[nth]
