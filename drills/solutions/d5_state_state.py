"""Reference solution — D5-B state and recovery."""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path

MANIFEST_NAME = "manifest.json"


@dataclass
class Finding:
    key: str
    detail: str
    location: str | None = None


class Scratchpad:
    def __init__(self, path: Path):
        self.path = Path(path)
        self._findings: list[Finding] = []
        if self.path.exists():
            raw = json.loads(self.path.read_text())
            self._findings = [Finding(**f) for f in raw]

    def _flush(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps([asdict(f) for f in self._findings], indent=2))

    def record(self, finding: Finding) -> None:
        self._findings.append(finding)
        self._flush()

    def lookup(self, key: str) -> list[Finding]:
        return [f for f in self._findings if f.key == key]

    def all(self) -> list[Finding]:
        return list(self._findings)

    @classmethod
    def load(cls, path: Path) -> "Scratchpad":
        return cls(path)


def summarize_phase(phase: str, findings: list[Finding], max_items: int = 10) -> str:
    lines = [f"=== Phase complete: {phase} ==="]
    if not findings:
        lines.append("(no findings recorded)")
        return "\n".join(lines)

    for f in findings[:max_items]:
        loc = f" [{f.location}]" if f.location else ""
        lines.append(f"- {f.key}: {f.detail}{loc}")

    dropped = len(findings) - max_items
    if dropped > 0:
        lines.append(f"({dropped} further findings omitted from this summary)")
    return "\n".join(lines)


def export_state(root: Path, agent: str, state: dict) -> Path:
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    path = root / f"{agent}.json"
    path.write_text(json.dumps(state, indent=2))
    return path


def write_manifest(root: Path, phase: str, agents: list[str]) -> Path:
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    path = root / MANIFEST_NAME
    path.write_text(json.dumps({"phase": phase, "agents": list(agents)}, indent=2))
    return path


def load_manifest(root: Path) -> dict | None:
    path = Path(root) / MANIFEST_NAME
    if not path.exists():
        return None
    return json.loads(path.read_text())


def recover(root: Path) -> dict:
    root = Path(root)
    manifest = load_manifest(root)
    if manifest is None:
        return {"phase": None, "agents": {}, "missing": [], "resumable": False}

    agents, missing = {}, []
    for name in manifest.get("agents", []):
        path = root / f"{name}.json"
        if path.exists():
            agents[name] = json.loads(path.read_text())
        else:
            missing.append(name)
    return {"phase": manifest.get("phase"), "agents": agents,
            "missing": missing, "resumable": True}


def resume_prompt(recovered: dict) -> str:
    if not recovered.get("resumable"):
        return "No prior state found. Starting fresh."

    lines = [f"Resuming at phase: {recovered['phase']}", "", "Recovered agent state:"]
    for name, state in recovered["agents"].items():
        lines.append(f"- {name}: {json.dumps(state)}")

    if recovered["missing"]:
        lines += [
            "",
            "Lost to the crash — this work did NOT complete and must be redone. "
            "Do not treat these areas as covered:",
        ]
        lines += [f"- {name}" for name in recovered["missing"]]
    return "\n".join(lines)
