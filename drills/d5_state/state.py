"""DRILL D5-B — Context and state across long explorations.

Objective: 5.4 (scratchpad files, phase summarisation before spawning,
                structured state export and manifest-based recovery)

Three hours into a large exploration, a session starts describing "the
typical repository pattern" instead of naming the class it identified in
hour one. Nothing crashed; the context just degraded. And when something
does crash, four hours of findings go with it.

Both problems are solved by getting findings out of volatile context and
into files.

Run:  pytest d5_state -q
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

MANIFEST_NAME = "manifest.json"


@dataclass
class Finding:
    """One concrete thing discovered during exploration."""
    key: str
    detail: str
    location: str | None = None


class Scratchpad:
    """A findings file that outlives the context window.

    The agent writes concrete discoveries here and reads them back when
    answering later questions, instead of relying on a context that is
    quietly degrading.
    """

    def __init__(self, path: Path):
        self.path = Path(path)
        # TODO: initialise storage, loading any existing file
        raise NotImplementedError

    def record(self, finding: Finding) -> None:
        """Append a finding and persist immediately.

        Persist on every write — a scratchpad that only flushes at the
        end is useless for the crash it exists to survive.
        """
        # TODO
        raise NotImplementedError

    def lookup(self, key: str) -> list[Finding]:
        """Every finding stored under this key, in insertion order."""
        # TODO
        raise NotImplementedError

    def all(self) -> list[Finding]:
        # TODO
        raise NotImplementedError

    @classmethod
    def load(cls, path: Path) -> "Scratchpad":
        """Reopen an existing scratchpad, findings intact."""
        # TODO
        raise NotImplementedError


def summarize_phase(phase: str, findings: list[Finding], max_items: int = 10) -> str:
    """Condense a phase's findings for injection into the next phase.

    Subagents spawned for phase two do not inherit phase one's context,
    and handing them the raw discovery output defeats the point of
    isolating it. Produce a compact summary that:

      - names the phase
      - lists at most max_items findings as "key: detail" lines,
        including each finding's location when it has one
      - when findings were dropped, says how many, so the reader knows
        the summary is partial rather than complete
    """
    # TODO
    raise NotImplementedError


def export_state(root: Path, agent: str, state: dict) -> Path:
    """Write one agent's structured state to a known location.

    Write to <root>/<agent>.json and return the path. Create root if
    needed.
    """
    # TODO
    raise NotImplementedError


def write_manifest(root: Path, phase: str, agents: list[str]) -> Path:
    """Record what a resuming coordinator needs to find the state.

    Write <root>/manifest.json containing at least "phase" and "agents",
    and return the path.
    """
    # TODO
    raise NotImplementedError


def load_manifest(root: Path) -> dict | None:
    """Read the manifest back. Return None when there is nothing to resume."""
    # TODO
    raise NotImplementedError


def recover(root: Path) -> dict:
    """Reassemble everything a crashed run left behind.

    Return:
      {
        "phase": str | None,          from the manifest
        "agents": {name: state},      each agent's exported state
        "missing": [name, ...],       listed in the manifest, no file on disk
        "resumable": bool,            True when a manifest exists
      }

    An agent that never got to export must show up in "missing" rather
    than being silently absent — the coordinator needs to know that
    branch of work was lost.
    """
    # TODO
    raise NotImplementedError


def resume_prompt(recovered: dict) -> str:
    """Build the context injected into agents on resume.

    Must name the phase being resumed, include each recovered agent's
    state, and explicitly flag anything under "missing" as needing
    redoing. A resumed agent that isn't told what was lost will assume
    coverage it doesn't have.
    """
    # TODO
    raise NotImplementedError
