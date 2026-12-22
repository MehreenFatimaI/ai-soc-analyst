"""Rebuild the labelled evaluation logs in eval/golden/. Usage: python scripts/build_golden_set.py"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from socanalyst.config import PROJECT_ROOT
from socanalyst.evaluation import GoldenSet, GoldenSetBuilder

GOLDEN_DIR = os.path.join(PROJECT_ROOT, "eval", "golden")

if __name__ == "__main__":
    scenarios = GoldenSetBuilder().build()
    GoldenSet.write(GOLDEN_DIR, scenarios)
    print(f"Wrote {len(scenarios)} scenarios to {GOLDEN_DIR}")
