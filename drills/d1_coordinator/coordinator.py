"""DRILL D1-C — Coordinator and subagent orchestration.

Objectives: 1.2 (hub-and-spoke, dynamic selection, scope partitioning,
                 iterative refinement)
            1.3 (Task tool, explicit context passing, parallel spawning,
                 structured content/metadata separation)

Domain 1 is 27% of the exam and this is the half of it the other drills
don't touch.

The runtime in `harness/mock_task.py` enforces context isolation the way
production does: a subagent behaviour is a function of the prompt string
and nothing else. If your coordinator doesn't put prior findings into the
prompt, the subagent genuinely cannot see them.

Run:  pytest d1_coordinator -q
"""
from __future__ import annotations

from dataclasses import dataclass, field

from harness.mock_task import AgentDefinition, TaskCall, TaskRuntime

MAX_REFINEMENT_ROUNDS = 2


@dataclass
class Query:
    """A research request.

    kind is one of:
      "fact_lookup"      a single checkable fact
      "document_review"  analyse documents already in hand, no web search
      "survey"           broad topic needing search, analysis, synthesis
    """
    topic: str
    kind: str
    subtopics: list[str] = field(default_factory=list)
    documents: list[str] = field(default_factory=list)


def build_coordinator() -> AgentDefinition:
    """Return the coordinator's AgentDefinition.

    Name it "coordinator". It has to be able to spawn subagents — that
    goes through the Task tool, so think about what allowed_tools needs
    to contain. A coordinator that can't delegate does the work itself
    and produces shallow output.
    """
    # TODO
    raise NotImplementedError


def select_subagents(query: Query) -> list[str]:
    """Choose which subagents this query actually needs.

    Running the full pipeline for every query means a single-fact lookup
    costs the same as a broad survey. Decide from the query:

      "fact_lookup"      -> ["search"]
      "document_review"  -> ["analysis", "synthesis"]
      "survey"           -> ["search", "analysis", "synthesis"]

    Return names in pipeline order. Raise ValueError on an unknown kind.
    """
    # TODO
    raise NotImplementedError


def partition_scope(subtopics: list[str], n_agents: int) -> list[list[str]]:
    """Split subtopics across n_agents so they don't duplicate work.

    Three search agents handed the same broad topic return the same
    sources. Every subtopic must appear in exactly one partition, all of
    them must be covered, and the partitions must be balanced to within
    one item. Return exactly n_agents lists (some may be empty if there
    are fewer subtopics than agents).
    """
    # TODO
    raise NotImplementedError


def build_subagent_prompt(task: str, prior_findings: list[dict] | None = None) -> str:
    """Compose the prompt for a subagent.

    Subagents do not inherit the coordinator's conversation. Anything
    they need has to be in this string. When prior_findings is supplied,
    each one must appear with its metadata intact — claim, source, and
    published date — so attribution survives the handoff rather than
    being reconstructed downstream.

    Each finding dict has keys: claim, source, published.
    """
    # TODO
    raise NotImplementedError


def detect_gaps(synthesis_output: dict, requested: list[str]) -> list[str]:
    """Which requested subtopics the synthesis didn't cover.

    synthesis_output has a "covered" key listing subtopics it addressed.
    Return the requested subtopics missing from it, preserving the order
    they were requested in.
    """
    # TODO
    raise NotImplementedError


def run_research(runtime: TaskRuntime, query: Query, n_search_agents: int = 2) -> dict:
    """Orchestrate the whole thing.

    Requirements, all of which are tested:

    1. Spawn only the subagents select_subagents() returns.
    2. Partition the subtopics across n_search_agents and spawn them all
       in ONE call to runtime.spawn() — parallel Tasks are multiple calls
       in a single response, not one per turn.
    3. Spawn analysis only after search results exist, and pass those
       results into its prompt.
    4. Spawn synthesis after analysis, passing the accumulated findings
       with their metadata.
    5. Every spawn goes through the coordinator. Subagents never invoke
       each other — that's what routing through the hub buys you.
    6. If synthesis leaves requested subtopics uncovered, re-delegate to
       search with targeted prompts naming those subtopics, then
       re-invoke synthesis. Cap this at MAX_REFINEMENT_ROUNDS.
    7. If a subagent fails, keep the successful results and continue.
       Record what failed under "coverage_gaps" rather than aborting or
       silently dropping it.

    Subagent output shapes (from the scripted behaviours):
      search    -> {"findings": [{claim, source, published}, ...]}
      analysis  -> {"findings": [...]}
      synthesis -> {"report": str, "covered": [subtopic, ...]}

    Return:
      {
        "report": str | None,
        "findings": [...],          all findings gathered, in order
        "covered": [...],
        "coverage_gaps": [...],     uncovered subtopics + failed agents
        "refinement_rounds": int,
      }
    """
    # TODO
    raise NotImplementedError
