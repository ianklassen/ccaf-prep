import sys
from pathlib import Path

# Make `harness` and each drill package importable when pytest is run
# from the drills/ directory or from the repo root.
sys.path.insert(0, str(Path(__file__).resolve().parent))
