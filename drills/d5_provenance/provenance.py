"""DRILL D5-C — Provenance and uncertainty in multi-source synthesis.

Objective: 5.6 (claim-source mappings through synthesis, conflict
                annotation with attribution, temporal data, coverage
                reporting that distinguishes established from contested)

Every subagent cites correctly. The final report has accurate claims and
no traceable sources. Attribution didn't fail at any single step — it
leaked out during the compression between them.

The rules this drill encodes:
  - a claim travels with its source or it doesn't travel
  - two credible sources that disagree both survive, annotated; you do
    not average them and you do not pick one
  - two figures with different dates are not a contradiction
  - a report says which findings are well-supported and which topics
    nobody covered

Run:  pytest d5_provenance -q
"""
from __future__ import annotations

from dataclasses import dataclass

TEMPORAL_SPAN_DAYS = 365


@dataclass(frozen=True)
class Claim:
    """One assertion, inseparable from where it came from.

    metric groups claims that are about the same quantity, so conflicts
    can be found. value is the figure when there is one.
    """
    text: str
    source: str
    published: str          # ISO date, YYYY-MM-DD
    topic: str
    metric: str | None = None
    value: float | None = None
    excerpt: str | None = None


def merge_findings(groups: list[list[Claim]]) -> list[Claim]:
    """Combine findings from several subagents into one list.

    Deduplicate on the full identity of a claim — same text from two
    different sources is two claims, because the corroboration is the
    point. Preserve first-seen order.
    """
    # TODO
    raise NotImplementedError


def find_conflicts(claims: list[Claim]) -> list[dict]:
    """Locate claims about the same metric that disagree.

    Two claims conflict when they share a metric, both have values, and
    those values differ by more than 1%% of the larger. Group by metric
    and return one entry per conflicted metric:

      {"metric": str, "claims": [Claim, ...], "temporal": bool}

    temporal is True when the earliest and latest published dates in the
    group are more than TEMPORAL_SPAN_DAYS apart — a 2019 figure and a
    2024 figure are a time series, not a contradiction. Two reports
    published a fortnight apart that disagree are a genuine dispute, so
    a bare date inequality is the wrong test.

    Return entries sorted by metric name. Metrics that agree are not
    conflicts and must not appear.
    """
    # TODO
    raise NotImplementedError


def resolve_conflict(entry: dict) -> dict:
    """Decide how a conflict is presented. Never pick a winner.

    Return {"treatment": str, "note": str} where treatment is:
      "temporal"  -> the values differ across dates; present as a change
                     over time, oldest to newest
      "contested" -> same period, credible sources disagree; present
                     both with attribution and let the reader see it

    The note must name every source involved, and for a temporal entry
    must include the dates.
    """
    # TODO
    raise NotImplementedError


def coverage_report(claims: list[Claim], requested_topics: list[str],
                    min_sources: int = 2) -> dict:
    """Split requested topics by how well they are supported.

    A topic is well-supported when at least min_sources DISTINCT sources
    speak to it — one source repeated is not corroboration.

    Return:
      {
        "well_supported": [topic, ...],   in requested order
        "thin":           [topic, ...],   covered, but by too few sources
        "gaps":           [topic, ...],   no claims at all
      }
    """
    # TODO
    raise NotImplementedError


def render_report(claims: list[Claim], requested_topics: list[str]) -> str:
    """Assemble the final report.

    Required structure, in this order:
      1. a "Well-established" section for topics meeting the source bar
      2. a "Contested" section for each conflict, showing every value
         with its source, using the treatment from resolve_conflict
      3. a "Coverage gaps" section naming topics nobody covered

    Every claim rendered anywhere must carry its source. A report that
    states a figure without saying where it came from has lost the
    provenance this whole drill is about.
    """
    # TODO
    raise NotImplementedError
