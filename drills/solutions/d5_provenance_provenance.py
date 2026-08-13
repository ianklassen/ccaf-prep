"""Reference solution — D5-C provenance and uncertainty."""
from __future__ import annotations

from collections import OrderedDict, defaultdict
from dataclasses import dataclass
from datetime import date

TEMPORAL_SPAN_DAYS = 365


@dataclass(frozen=True)
class Claim:
    text: str
    source: str
    published: str
    topic: str
    metric: str | None = None
    value: float | None = None
    excerpt: str | None = None


def merge_findings(groups: list[list[Claim]]) -> list[Claim]:
    seen = OrderedDict()
    for group in groups:
        for claim in group:
            seen.setdefault(claim, None)
    return list(seen.keys())


def find_conflicts(claims: list[Claim]) -> list[dict]:
    by_metric: dict[str, list[Claim]] = defaultdict(list)
    for c in claims:
        if c.metric and c.value is not None:
            by_metric[c.metric].append(c)

    entries = []
    for metric, group in by_metric.items():
        values = [c.value for c in group]
        largest = max(abs(v) for v in values) or 1.0
        if max(values) - min(values) <= 0.01 * largest:
            continue                                   # agreement, not conflict
        dates = sorted(date.fromisoformat(c.published) for c in group)
        span = (dates[-1] - dates[0]).days
        entries.append({"metric": metric, "claims": list(group),
                        "temporal": span > TEMPORAL_SPAN_DAYS})
    return sorted(entries, key=lambda e: e["metric"])


def resolve_conflict(entry: dict) -> dict:
    claims = sorted(entry["claims"], key=lambda c: c.published)
    if entry["temporal"]:
        trail = "; ".join(f"{c.value} as of {c.published} ({c.source})" for c in claims)
        return {
            "treatment": "temporal",
            "note": (f"{entry['metric']} changed over time rather than being disputed: "
                     f"{trail}."),
        }
    trail = "; ".join(f"{c.value} ({c.source}, {c.published})" for c in claims)
    return {
        "treatment": "contested",
        "note": (f"Credible sources disagree on {entry['metric']} for the same period: "
                 f"{trail}. Both are reported; no single value is adopted."),
    }


def coverage_report(claims: list[Claim], requested_topics: list[str],
                    min_sources: int = 2) -> dict:
    sources_by_topic: dict[str, set[str]] = defaultdict(set)
    for c in claims:
        sources_by_topic[c.topic].add(c.source)

    well, thin, gaps = [], [], []
    for topic in requested_topics:
        n = len(sources_by_topic.get(topic, ()))
        if n == 0:
            gaps.append(topic)
        elif n < min_sources:
            thin.append(topic)
        else:
            well.append(topic)
    return {"well_supported": well, "thin": thin, "gaps": gaps}


def render_report(claims: list[Claim], requested_topics: list[str]) -> str:
    coverage = coverage_report(claims, requested_topics)
    conflicts = find_conflicts(claims)
    conflicted_metrics = {e["metric"] for e in conflicts}

    lines = ["## Well-established", ""]
    established = [
        c for c in claims
        if c.topic in coverage["well_supported"] and c.metric not in conflicted_metrics
    ]
    if established:
        for c in established:
            lines.append(f"- {c.text} — {c.source} ({c.published})")
    else:
        lines.append("- No findings met the corroboration threshold.")

    lines += ["", "## Contested", ""]
    if conflicts:
        for entry in conflicts:
            resolution = resolve_conflict(entry)
            lines.append(f"### {entry['metric']} ({resolution['treatment']})")
            for c in sorted(entry["claims"], key=lambda x: x.published):
                lines.append(f"- {c.value}: {c.text} — {c.source} ({c.published})")
            lines.append(f"  {resolution['note']}")
            lines.append("")
    else:
        lines += ["- No conflicting values across sources.", ""]

    lines += ["## Coverage gaps", ""]
    if coverage["gaps"] or coverage["thin"]:
        for topic in coverage["gaps"]:
            lines.append(f"- {topic}: no sources found. Conclusions here are unsupported.")
        for topic in coverage["thin"]:
            lines.append(f"- {topic}: single source only; treat as provisional.")
    else:
        lines.append("- All requested topics met the source threshold.")

    return "\n".join(lines)
