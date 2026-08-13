"""Grades the tree you built in d3_config/workspace/."""
from pathlib import Path

import pytest

from harness.config_lint import lint

WORKSPACE = Path(__file__).parent / "workspace"
RESULTS = {c.id: c for c in lint(WORKSPACE)}


def _check(cid):
    c = RESULTS[cid]
    if not c.passed:
        pytest.fail(f"[obj {c.objective}] {c.detail}")


@pytest.mark.parametrize("cid", sorted(RESULTS))
def test_config_requirement(cid):
    _check(cid)
