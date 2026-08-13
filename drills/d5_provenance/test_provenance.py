import pytest

from d5_provenance.provenance import (
    Claim, coverage_report, find_conflicts, merge_findings,
    render_report, resolve_conflict,
)

MUSIC_A = Claim("Streaming revenue reached $4.2B", "https://ifpi.org/r1", "2024-06-01",
                topic="music", metric="music_revenue", value=4.2)
MUSIC_B = Claim("Streaming revenue reached $6.8B", "https://midia.co/r2", "2024-05-20",
                topic="music", metric="music_revenue", value=6.8)
MUSIC_OLD = Claim("Streaming revenue reached $2.1B", "https://ifpi.org/r0", "2019-06-01",
                  topic="music", metric="music_revenue", value=2.1)
FILM = Claim("VFX budgets fell 8%", "https://variety.com/x", "2024-04-02",
             topic="film", metric="vfx_budget", value=-8.0)
FILM2 = Claim("VFX budgets fell 8%", "https://thr.com/y", "2024-04-09",
              topic="film", metric="vfx_budget", value=-8.0)
WRITING = Claim("Ghostwriting demand up", "https://authorsguild.org/z", "2024-03-01",
                topic="writing")


# --- merge ----------------------------------------------------------------

def test_merge_flattens_groups():
    out = merge_findings([[MUSIC_A], [FILM, WRITING]])
    assert len(out) == 3


def test_merge_preserves_order():
    out = merge_findings([[MUSIC_A], [FILM]])
    assert out[0] is MUSIC_A or out[0] == MUSIC_A


def test_merge_dedupes_identical_claims():
    assert len(merge_findings([[MUSIC_A], [MUSIC_A]])) == 1


def test_merge_keeps_same_text_from_different_sources():
    out = merge_findings([[FILM], [FILM2]])
    assert len(out) == 2, (
        "two sources saying the same thing is corroboration — collapsing them "
        "destroys the evidence that it is corroborated"
    )


def test_merge_never_strips_source():
    for c in merge_findings([[MUSIC_A, FILM], [WRITING]]):
        assert c.source


# --- conflicts ------------------------------------------------------------

def test_agreeing_claims_are_not_a_conflict():
    assert find_conflicts([FILM, FILM2]) == []


def test_disagreeing_same_period_claims_conflict():
    c = find_conflicts([MUSIC_A, MUSIC_B])
    assert len(c) == 1
    assert c[0]["metric"] == "music_revenue"
    assert len(c[0]["claims"]) == 2


def test_conflict_across_years_is_flagged_temporal():
    c = find_conflicts([MUSIC_A, MUSIC_OLD])
    assert c[0]["temporal"] is True, (
        "a 2019 figure and a 2024 figure differ because time passed, not "
        "because a source is wrong"
    )


def test_same_period_conflict_is_not_temporal():
    assert find_conflicts([MUSIC_A, MUSIC_B])[0]["temporal"] is False


def test_claims_without_values_do_not_conflict():
    assert find_conflicts([WRITING, MUSIC_A]) == []


def test_conflicts_sorted_by_metric():
    odd = Claim("VFX budgets rose 30%", "https://deadline.com/q", "2024-04-03",
                topic="film", metric="vfx_budget", value=30.0)
    metrics = [e["metric"] for e in find_conflicts([MUSIC_A, MUSIC_B, FILM, odd])]
    assert metrics == sorted(metrics)


# --- resolution -----------------------------------------------------------

def test_contested_keeps_both_sources():
    r = resolve_conflict(find_conflicts([MUSIC_A, MUSIC_B])[0])
    assert r["treatment"] == "contested"
    assert "ifpi.org" in r["note"] and "midia.co" in r["note"]


def test_contested_note_does_not_invent_an_average():
    r = resolve_conflict(find_conflicts([MUSIC_A, MUSIC_B])[0])
    assert "5.5" not in r["note"], "averaging produces a number no source supports"


def test_temporal_treatment_includes_dates():
    r = resolve_conflict(find_conflicts([MUSIC_A, MUSIC_OLD])[0])
    assert r["treatment"] == "temporal"
    assert "2019" in r["note"] and "2024" in r["note"]


# --- coverage -------------------------------------------------------------

def test_topic_with_two_distinct_sources_is_well_supported():
    r = coverage_report([MUSIC_A, MUSIC_B, FILM], ["music", "film", "games"])
    assert r["well_supported"] == ["music"]


def test_single_source_topic_is_thin():
    r = coverage_report([MUSIC_A, MUSIC_B, FILM], ["music", "film", "games"])
    assert r["thin"] == ["film"]


def test_uncovered_topic_is_a_gap():
    r = coverage_report([MUSIC_A, MUSIC_B, FILM], ["music", "film", "games"])
    assert r["gaps"] == ["games"]


def test_repeated_source_is_not_corroboration():
    dup = Claim("Streaming revenue reached $4.2B", "https://ifpi.org/r1", "2024-06-01",
                topic="music", metric="music_revenue", value=4.2, excerpt="again")
    r = coverage_report([MUSIC_A, dup], ["music"])
    assert r["thin"] == ["music"], "one source cited twice is still one source"


def test_requested_order_is_preserved():
    r = coverage_report([MUSIC_A, MUSIC_B], ["zebra", "music", "alpha"])
    assert r["gaps"] == ["zebra", "alpha"]


# --- report ---------------------------------------------------------------

def test_report_has_all_three_sections():
    out = render_report([MUSIC_A, MUSIC_B, FILM], ["music", "film", "games"])
    low = out.lower()
    assert "well-established" in low
    assert "contested" in low
    assert "coverage gap" in low


def test_report_shows_both_conflicting_values_with_sources():
    out = render_report([MUSIC_A, MUSIC_B], ["music"])
    assert "4.2" in out and "6.8" in out
    assert "ifpi.org" in out and "midia.co" in out


def test_report_names_the_gap():
    assert "games" in render_report([MUSIC_A, MUSIC_B], ["music", "games"])


def test_every_figure_in_the_report_carries_a_source():
    out = render_report([MUSIC_A, MUSIC_B, FILM, WRITING], ["music", "film", "writing"])
    for line in out.splitlines():
        if any(tok in line for tok in ("4.2", "6.8", "-8.0", "8%")):
            assert "http" in line, f"figure without attribution: {line!r}"


def test_report_section_order():
    out = render_report([MUSIC_A, MUSIC_B, FILM], ["music", "film", "games"])
    low = out.lower()
    assert low.index("well-established") < low.index("contested") < low.index("coverage gap")
