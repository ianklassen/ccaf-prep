import pytest

from harness.mock_task import (
    AgentDefinition, TaskCall, TaskRuntime, TaskToolUnavailable,
)
from d1_coordinator.coordinator import (
    MAX_REFINEMENT_ROUNDS, Query, build_coordinator, build_subagent_prompt,
    detect_gaps, partition_scope, run_research, select_subagents,
)

CREATIVE = ["music", "writing", "film", "visual arts"]


# --- scripted subagents ---------------------------------------------------

def _mentioned(prompt: str, subtopics=CREATIVE) -> list[str]:
    """A subagent only knows what its prompt says."""
    return [s for s in subtopics if s.lower() in prompt.lower()]


def search_behaviour(prompt: str) -> dict:
    return {"findings": [
        {"claim": f"{s} sector grew 4%", "source": f"https://example.org/{s.replace(' ', '-')}",
         "published": "2024-06-01"}
        for s in _mentioned(prompt)
    ]}


def analysis_behaviour(prompt: str) -> dict:
    return {"findings": [
        {"claim": f"{s} adoption is uneven", "source": f"doc-{s.replace(' ', '-')}.pdf",
         "published": "2024-02-11"}
        for s in _mentioned(prompt)
    ]}


def synthesis_behaviour(prompt: str) -> dict:
    """Covers exactly the subtopics it can actually see in its prompt.

    This is the mechanism: if the coordinator didn't pass findings
    forward, synthesis covers nothing.
    """
    seen = _mentioned(prompt)
    return {"report": "Report covering " + (", ".join(seen) or "nothing"), "covered": seen}


def make_runtime(failures=None, synthesis=None) -> TaskRuntime:
    agents = {
        "search": AgentDefinition("search", allowed_tools=["WebSearch"]),
        "analysis": AgentDefinition("analysis", allowed_tools=["Read"]),
        "synthesis": AgentDefinition("synthesis", allowed_tools=[]),
    }
    return TaskRuntime(
        agents,
        {"search": search_behaviour, "analysis": analysis_behaviour,
         "synthesis": synthesis or synthesis_behaviour},
        failures=failures,
    )


def survey() -> Query:
    return Query(topic="AI in creative industries", kind="survey", subtopics=list(CREATIVE))


# --- 1.3 Task tool availability -------------------------------------------

def test_coordinator_can_spawn():
    c = build_coordinator()
    assert c.can_spawn(), (
        "the coordinator's allowed_tools must include \"Task\" or it cannot delegate"
    )


def test_runtime_rejects_a_coordinator_without_task():
    """Same runtime, same call — the only difference is allowed_tools."""
    crippled = AgentDefinition("coordinator", allowed_tools=["Read", "WebSearch"])
    rt = make_runtime()
    with pytest.raises(TaskToolUnavailable):
        rt.spawn(crippled, [TaskCall("search", "go")])
    rt.spawn(build_coordinator(), [TaskCall("search", "go")])  # yours must work


# --- 1.2 dynamic subagent selection ---------------------------------------

def test_fact_lookup_uses_search_only():
    assert select_subagents(Query("who founded X", "fact_lookup")) == ["search"]


def test_document_review_skips_search():
    picked = select_subagents(Query("review these", "document_review", documents=["a.pdf"]))
    assert "search" not in picked
    assert picked == ["analysis", "synthesis"]


def test_survey_uses_full_pipeline():
    assert select_subagents(survey()) == ["search", "analysis", "synthesis"]


def test_unknown_kind_raises():
    with pytest.raises(ValueError):
        select_subagents(Query("?", "vibes"))


def test_lookup_does_not_run_the_full_pipeline():
    rt = make_runtime()
    run_research(rt, Query("who founded X", "fact_lookup"))
    assert set(rt.spawned) == {"search"}, (
        "a single-fact lookup should not cost a full survey"
    )


# --- 1.2 scope partitioning -----------------------------------------------

def test_partition_covers_everything_exactly_once():
    parts = partition_scope(CREATIVE, 2)
    flat = [s for p in parts for s in p]
    assert sorted(flat) == sorted(CREATIVE)
    assert len(flat) == len(set(flat)), "a subtopic assigned twice is duplicated work"


def test_partition_returns_one_list_per_agent():
    assert len(partition_scope(CREATIVE, 3)) == 3


def test_partition_is_balanced():
    parts = partition_scope(CREATIVE, 3)
    sizes = [len(p) for p in parts]
    assert max(sizes) - min(sizes) <= 1


def test_partition_handles_more_agents_than_subtopics():
    parts = partition_scope(["music"], 3)
    assert len(parts) == 3
    assert sum(len(p) for p in parts) == 1


def test_search_agents_get_disjoint_scopes():
    rt = make_runtime()
    run_research(rt, survey(), n_search_agents=2)
    first_round = [p for p in rt.prompts["search"][:2]]
    a, b = set(_mentioned(first_round[0])), set(_mentioned(first_round[1]))
    assert a and b, "each search agent should receive some scope"
    assert not (a & b), f"overlapping scopes {a & b} — the agents will return the same sources"


# --- 1.3 parallel spawning ------------------------------------------------

def test_parallel_search_agents_share_one_turn():
    rt = make_runtime()
    run_research(rt, survey(), n_search_agents=2)
    first = rt.turns[0]
    assert len(first) == 2, (
        "parallel subagents are multiple Task calls in ONE response; "
        f"the first turn emitted {len(first)}"
    )
    assert {c.agent for c in first} == {"search"}


def test_dependent_stages_are_separate_turns():
    rt = make_runtime()
    run_research(rt, survey())
    assert rt.turn_index_of("search") < rt.turn_index_of("analysis") < rt.turn_index_of("synthesis")


# --- 1.3 explicit context passing -----------------------------------------

def test_synthesis_prompt_carries_prior_findings():
    rt = make_runtime()
    run_research(rt, survey())
    prompt = rt.prompt_for("synthesis")
    assert _mentioned(prompt), (
        "synthesis received no prior findings — subagents do not inherit the "
        "coordinator's context, so the findings have to be in the prompt"
    )


def test_synthesis_actually_covers_the_topic():
    """The consequence of the previous test, observed end to end."""
    out = run_research(make_runtime(), survey())
    assert set(out["covered"]) == set(CREATIVE)
    assert not out["coverage_gaps"]


def test_prompt_preserves_source_metadata():
    findings = [{"claim": "music revenue rose 4%",
                 "source": "https://example.org/music",
                 "published": "2024-06-01"}]
    p = build_subagent_prompt("Synthesise the findings.", findings)
    assert "music revenue rose 4%" in p
    assert "https://example.org/music" in p, "the source must survive the handoff"
    assert "2024-06-01" in p, "the date must survive, or temporal differences read as conflicts"


def test_prompt_without_findings_still_carries_the_task():
    p = build_subagent_prompt("Search for coverage of film production.")
    assert "film production" in p


# --- 1.2 hub-and-spoke ----------------------------------------------------

def test_every_spawn_comes_from_the_coordinator():
    rt = make_runtime()
    run_research(rt, survey())
    assert set(rt.callers) == {"coordinator"}, (
        f"non-coordinator callers {set(rt.callers) - {'coordinator'}} — "
        "routing subagent traffic peer-to-peer loses the hub's error handling "
        "and observability"
    )


# --- 1.2 iterative refinement ---------------------------------------------

def test_detect_gaps():
    assert detect_gaps({"covered": ["visual arts"]}, CREATIVE) == ["music", "writing", "film"]


def test_detect_gaps_empty_when_complete():
    assert detect_gaps({"covered": list(CREATIVE)}, CREATIVE) == []


def test_coordinator_redelegates_on_coverage_gaps():
    """Synthesis reports only visual arts on the first pass, then behaves
    normally. The coordinator should notice and go back for the rest."""
    state = {"n": 0}

    def narrow_then_full(prompt):
        state["n"] += 1
        if state["n"] == 1:
            return {"report": "Visual arts only", "covered": ["visual arts"]}
        return synthesis_behaviour(prompt)

    rt = make_runtime(synthesis=narrow_then_full)
    out = run_research(rt, survey())

    assert rt.invocations("synthesis") >= 2, (
        "synthesis was never re-invoked; identifying gaps and re-delegating is "
        "the coordinator's job, not something the reader is left to notice"
    )
    assert out["refinement_rounds"] >= 1
    later = " ".join(rt.prompts["search"][2:])
    assert any(s in later.lower() for s in ("music", "writing", "film")), (
        "re-delegation should name the uncovered subtopics, not repeat the original query"
    )


def test_refinement_is_capped():
    rt = make_runtime(synthesis=lambda p: {"report": "stuck", "covered": ["visual arts"]})
    out = run_research(rt, survey())
    assert out["refinement_rounds"] <= MAX_REFINEMENT_ROUNDS, "refinement must terminate"
    assert out["coverage_gaps"], "unclosed gaps should be reported, not hidden"


# --- 5.3 / 1.2 partial results --------------------------------------------

def test_search_failure_does_not_abort_the_run():
    rt = make_runtime(failures={"search": {"failureType": "timeout", "rounds": 1}})
    out = run_research(rt, survey())
    assert out["report"] is not None, "one subagent timing out should not kill the workflow"


def test_failure_is_recorded_not_swallowed():
    rt = make_runtime(failures={"search": {"failureType": "timeout"}})
    out = run_research(rt, survey())
    assert out["coverage_gaps"], (
        "a failed subagent must surface in coverage_gaps; returning a clean-looking "
        "report over missing data is the silent-suppression anti-pattern"
    )
