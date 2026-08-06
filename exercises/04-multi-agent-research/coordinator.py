"""
Coordinator for a multi-agent research pipeline. See README's note on SDK
surface -- this is a pattern sketch, not exact Agent SDK syntax.
"""

from dataclasses import dataclass, field


@dataclass
class Finding:
    claim: str
    evidence_excerpt: str
    source: str
    publication_date: str | None = None


@dataclass
class SubagentResult:
    subtopic: str
    findings: list[Finding] = field(default_factory=list)
    error: dict | None = None  # structured error context, see error_propagation.py


def decompose_topic(topic: str) -> list[str]:
    """
    TODO (README step 1): decompose `topic` into subtopics for parallel
    research. Test against a genuinely broad topic and check coverage.

    The exam's own failure case (sample Question 7): "impact of AI on
    creative industries" decomposed into only "AI in digital art creation",
    "AI in graphic design", "AI in photography" -- completely missing music,
    writing, and film. The subagents would execute correctly; the problem is
    what they're assigned. Don't repeat that mistake here.
    """
    raise NotImplementedError("TODO: decompose topic into subtopics")


def spawn_subagents_parallel(subtopics: list[str]) -> list[SubagentResult]:
    """
    TODO (README step 2): in a real Agent SDK session, this issues multiple
    Task tool calls within a single coordinator response -- not one call,
    wait for result, next call. Simulate that batching behavior here even
    with stub subagent functions (see subagents.py), so the habit is the
    parallel-dispatch pattern, not sequential.

    Also: pass each subagent its context explicitly. Subagents do NOT
    automatically inherit the coordinator's conversation history (Task 1.3).
    """
    raise NotImplementedError("TODO: spawn subagents in parallel with explicit context")


def synthesize(results: list[SubagentResult]) -> dict:
    """
    TODO (README steps 3 & 5): combine findings while preserving:

    - claim-source attribution (don't collapse findings into unattributed
      prose -- Task 5.6)
    - conflicting statistics from different credible sources, annotated with
      both sources rather than arbitrarily picking one (Task 5.6)
    - coverage gaps from any subagent that returned an error, explicitly
      noted rather than silently omitted (Task 5.3)

    Return something with an explicit structure distinguishing
    well-established findings from contested ones.
    """
    well_established: list[Finding] = []
    contested: list[dict] = []  # each: {"claim_area": ..., "values": [(value, source), ...]}
    coverage_gaps: list[str] = []

    for result in results:
        if result.error:
            # TODO: annotate the gap rather than dropping this subtopic silently
            coverage_gaps.append(result.subtopic)
            continue
        # TODO: fold result.findings into well_established / contested

    return {
        "well_established": well_established,
        "contested": contested,
        "coverage_gaps": coverage_gaps,
    }


def run_research(topic: str) -> dict:
    subtopics = decompose_topic(topic)
    results = spawn_subagents_parallel(subtopics)
    return synthesize(results)


if __name__ == "__main__":
    print(run_research("impact of AI on creative industries"))
