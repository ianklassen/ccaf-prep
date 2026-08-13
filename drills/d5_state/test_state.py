import json

import pytest

from d5_state.state import (
    Finding, Scratchpad, export_state, load_manifest, recover,
    resume_prompt, summarize_phase, write_manifest,
)


# --- scratchpad -----------------------------------------------------------

def test_record_and_lookup(tmp_path):
    sp = Scratchpad(tmp_path / "scratch.json")
    sp.record(Finding("auth", "RefundAuthorizer validates the ledger", "src/billing/auth.py:41"))
    found = sp.lookup("auth")
    assert len(found) == 1
    assert "RefundAuthorizer" in found[0].detail


def test_lookup_missing_key_is_empty(tmp_path):
    assert Scratchpad(tmp_path / "s.json").lookup("nope") == []


def test_multiple_findings_per_key_keep_order(tmp_path):
    sp = Scratchpad(tmp_path / "s.json")
    for i in range(3):
        sp.record(Finding("flow", f"step {i}"))
    assert [f.detail for f in sp.lookup("flow")] == ["step 0", "step 1", "step 2"]


def test_persists_on_every_write(tmp_path):
    """A scratchpad that flushes at the end cannot survive a crash."""
    path = tmp_path / "s.json"
    sp = Scratchpad(path)
    sp.record(Finding("auth", "found it"))
    assert path.exists(), "nothing written to disk after record()"
    assert "found it" in path.read_text()


def test_survives_reopening(tmp_path):
    path = tmp_path / "s.json"
    sp = Scratchpad(path)
    sp.record(Finding("auth", "RefundAuthorizer at src/billing/auth.py"))
    sp.record(Finding("tests", "no coverage on the refund path"))

    reopened = Scratchpad.load(path)
    assert len(reopened.all()) == 2
    assert "RefundAuthorizer" in reopened.lookup("auth")[0].detail


def test_reopened_scratchpad_can_still_be_written(tmp_path):
    path = tmp_path / "s.json"
    Scratchpad(path).record(Finding("a", "one"))
    sp = Scratchpad.load(path)
    sp.record(Finding("b", "two"))
    assert len(Scratchpad.load(path).all()) == 2


def test_location_is_preserved(tmp_path):
    path = tmp_path / "s.json"
    Scratchpad(path).record(Finding("auth", "validates ledger", "src/billing/auth.py:41"))
    assert Scratchpad.load(path).lookup("auth")[0].location == "src/billing/auth.py:41"


# --- phase summarisation --------------------------------------------------

def test_summary_names_the_phase_and_findings():
    s = summarize_phase("structure mapping", [
        Finding("entry", "requests enter at api/router.py", "api/router.py"),
        Finding("store", "orders persist through OrderRepo"),
    ])
    assert "structure mapping" in s
    assert "OrderRepo" in s and "api/router.py" in s


def test_summary_truncates_and_says_so():
    findings = [Finding(f"k{i}", f"detail {i}") for i in range(25)]
    s = summarize_phase("discovery", findings, max_items=5)
    assert "detail 0" in s
    assert "detail 24" not in s
    assert "20" in s, "a truncated summary must say how many findings were dropped"


def test_summary_of_nothing_is_still_a_string():
    assert isinstance(summarize_phase("discovery", []), str)


# --- crash recovery -------------------------------------------------------

def test_export_writes_named_file(tmp_path):
    p = export_state(tmp_path, "search", {"visited": ["a", "b"]})
    assert p.exists() and p.name == "search.json"
    assert json.loads(p.read_text())["visited"] == ["a", "b"]


def test_export_creates_root(tmp_path):
    export_state(tmp_path / "run-1" / "state", "search", {"x": 1})
    assert (tmp_path / "run-1" / "state" / "search.json").exists()


def test_manifest_roundtrip(tmp_path):
    write_manifest(tmp_path, "phase-2", ["search", "analysis"])
    m = load_manifest(tmp_path)
    assert m["phase"] == "phase-2"
    assert m["agents"] == ["search", "analysis"]


def test_load_manifest_absent(tmp_path):
    assert load_manifest(tmp_path) is None


def test_recover_reassembles_state(tmp_path):
    export_state(tmp_path, "search", {"visited": ["a"]})
    export_state(tmp_path, "analysis", {"read": 4})
    write_manifest(tmp_path, "phase-2", ["search", "analysis"])

    r = recover(tmp_path)
    assert r["resumable"] is True
    assert r["phase"] == "phase-2"
    assert r["agents"]["search"]["visited"] == ["a"]
    assert r["agents"]["analysis"]["read"] == 4
    assert r["missing"] == []


def test_recover_flags_agents_that_never_exported(tmp_path):
    """The crash caught synthesis mid-flight."""
    export_state(tmp_path, "search", {"visited": ["a"]})
    write_manifest(tmp_path, "phase-2", ["search", "synthesis"])

    r = recover(tmp_path)
    assert r["missing"] == ["synthesis"], (
        "work lost to the crash must be reported, not silently absent"
    )
    assert "search" in r["agents"]


def test_recover_without_manifest(tmp_path):
    r = recover(tmp_path)
    assert r["resumable"] is False
    assert r["agents"] == {}


def test_resume_prompt_carries_state_and_losses(tmp_path):
    export_state(tmp_path, "search", {"visited": ["music", "film"]})
    write_manifest(tmp_path, "phase-2", ["search", "synthesis"])
    p = resume_prompt(recover(tmp_path))

    assert "phase-2" in p
    assert "music" in p, "recovered state must be injected, not just referenced"
    assert "synthesis" in p, "the resumed run must be told which work was lost"
