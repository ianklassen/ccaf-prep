"""Reference solution — D1-C coordinator orchestration."""
from __future__ import annotations

from dataclasses import dataclass, field

from harness.mock_task import AgentDefinition, TaskCall, TaskRuntime

MAX_REFINEMENT_ROUNDS = 2

PIPELINES = {
    "fact_lookup": ["search"],
    "document_review": ["analysis", "synthesis"],
    "survey": ["search", "analysis", "synthesis"],
}


@dataclass
class Query:
    topic: str
    kind: str
    subtopics: list[str] = field(default_factory=list)
    documents: list[str] = field(default_factory=list)


def build_coordinator() -> AgentDefinition:
    return AgentDefinition(
        name="coordinator",
        description="Decomposes research requests, delegates to specialists, aggregates results.",
        system_prompt=(
            "You coordinate a research team. Decide which specialists a query needs, "
            "partition scope so they do not duplicate work, and evaluate the synthesis "
            "for coverage gaps before returning. Specify goals and quality criteria, "
            "not step-by-step procedures."
        ),
        allowed_tools=["Task"],
    )


def select_subagents(query: Query) -> list[str]:
    try:
        return list(PIPELINES[query.kind])
    except KeyError:
        raise ValueError(f"unknown query kind: {query.kind!r}") from None


def partition_scope(subtopics: list[str], n_agents: int) -> list[list[str]]:
    parts: list[list[str]] = [[] for _ in range(n_agents)]
    for i, topic in enumerate(subtopics):
        parts[i % n_agents].append(topic)
    return parts


def build_subagent_prompt(task: str, prior_findings: list[dict] | None = None) -> str:
    parts = [task]
    if prior_findings:
        parts.append("\nFindings established so far. Preserve each claim's source "
                     "and date in anything you produce.\n")
        for f in prior_findings:
            parts.append(
                f"- claim: {f['claim']}\n"
                f"  source: {f['source']}\n"
                f"  published: {f['published']}"
            )
    return "\n".join(parts)


def detect_gaps(synthesis_output: dict, requested: list[str]) -> list[str]:
    covered = {c.lower() for c in synthesis_output.get("covered", [])}
    return [s for s in requested if s.lower() not in covered]


def _collect(results, findings, gaps):
    for r in results:
        if r.ok:
            findings.extend(r.output.get("findings", []))
        else:
            gaps.append(f"{r.agent}: {r.error.get('failureType', 'failed')}")
            findings.extend(r.partial)


def run_research(runtime: TaskRuntime, query: Query, n_search_agents: int = 2) -> dict:
    coordinator = build_coordinator()
    stages = select_subagents(query)
    findings: list[dict] = []
    coverage_gaps: list[str] = []
    report = None
    covered: list[str] = []
    rounds = 0

    # -- search: partitioned scope, all Tasks emitted in one response ----
    if "search" in stages:
        scopes = partition_scope(query.subtopics or [query.topic], n_search_agents)
        calls = [
            TaskCall("search", build_subagent_prompt(
                f"Research {query.topic}. Your assigned scope: {', '.join(scope)}."))
            for scope in scopes if scope
        ]
        _collect(runtime.spawn(coordinator, calls), findings, coverage_gaps)

    # -- analysis: needs what search found -------------------------------
    if "analysis" in stages:
        task = f"Analyse sources on {query.topic}."
        if query.documents:
            task += f" Documents: {', '.join(query.documents)}."
        if not findings and query.subtopics:
            task += f" Subtopics: {', '.join(query.subtopics)}."
        _collect(
            runtime.spawn(coordinator, [TaskCall("analysis", build_subagent_prompt(task, findings))]),
            findings, coverage_gaps,
        )

    # -- synthesis, with a capped refinement loop ------------------------
    if "synthesis" in stages:
        requested = query.subtopics or [query.topic]
        while True:
            results = runtime.spawn(coordinator, [TaskCall(
                "synthesis",
                build_subagent_prompt(f"Synthesise a cited report on {query.topic}.", findings),
            )])
            result = results[0]
            if not result.ok:
                coverage_gaps.append(f"synthesis: {result.error.get('failureType', 'failed')}")
                break
            report = result.output.get("report")
            covered = result.output.get("covered", [])

            gaps = detect_gaps(result.output, requested)
            if not gaps or rounds >= MAX_REFINEMENT_ROUNDS:
                if gaps:
                    coverage_gaps.extend(gaps)
                break

            rounds += 1
            scopes = partition_scope(gaps, min(n_search_agents, len(gaps)))
            calls = [
                TaskCall("search", build_subagent_prompt(
                    f"Targeted follow-up on {query.topic}. Uncovered so far: "
                    f"{', '.join(scope)}. Find sources for these specifically."))
                for scope in scopes if scope
            ]
            if calls:
                _collect(runtime.spawn(coordinator, calls), findings, coverage_gaps)

    return {
        "report": report,
        "findings": findings,
        "covered": covered,
        "coverage_gaps": coverage_gaps,
        "refinement_rounds": rounds,
    }
