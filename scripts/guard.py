"""Guard mode: propose blocks for serious incidents, ask a person to approve each one, and write the approved
rules to guard_output/ for review. Nothing is ever applied to the system.

Usage:
  python scripts/guard.py <log file> [--format iptables|ufw|nginx] [--min-severity high] [--allow IP ...]
  python scripts/guard.py <log file> --watch      follow the file and ask again when new incidents appear
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from socanalyst.config import PROJECT_ROOT, Settings
from socanalyst.guard import FORMATS, BlockPlanner, GuardSession, LogWatcher
from socanalyst.intel import IpReputationChecker, ThreatIntel
from socanalyst.models import Severity

OUTPUT_DIR = os.path.join(PROJECT_ROOT, "guard_output")


def main(args: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Guard mode: approve blocks for serious incidents.")
    parser.add_argument("log")
    parser.add_argument("--format", choices=FORMATS, default="iptables")
    parser.add_argument("--min-severity", choices=[s.name.lower() for s in Severity], default="high")
    parser.add_argument("--allow", nargs="*", default=[], help="IP addresses that must never be blocked")
    parser.add_argument("--watch", action="store_true", help="keep following the log file")
    parser.add_argument("--interval", type=float, default=5.0)
    options = parser.parse_args(args)

    reputation = IpReputationChecker(ThreatIntel.load(Settings.from_environment().threat_intel_dir))
    planner = BlockPlanner(reputation, Severity[options.min_severity.upper()], options.allow)
    session = GuardSession(planner, options.format, OUTPUT_DIR)
    watcher = LogWatcher(options.log)
    incidents = watcher.poll()
    print(f"{len(incidents)} incident(s) in {options.log}.")
    session.review(incidents)
    if options.watch:
        print(f"\nWatching {options.log} for new incidents. Press Ctrl+C to stop.")
        try:
            watcher.watch(session.review, options.interval)
        except KeyboardInterrupt:
            print("\nStopped.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
