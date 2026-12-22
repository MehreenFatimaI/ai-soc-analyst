"""Run the detection rules on a log file and print the alerts. Usage: python scripts/detect.py <log file>"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from socanalyst.detection import DetectionEngine
from socanalyst.parsers import LogReader


def main(args: list[str]) -> int:
    if len(args) != 1:
        print(__doc__)
        return 2

    result = LogReader().read_file(args[0])
    alerts = DetectionEngine().run(result.events)
    print(f"{len(result.events)} events, {len(result.skipped_lines)} skipped lines, {len(alerts)} alerts\n")
    for alert in alerts:
        lines = ",".join(str(number) for number in alert.line_numbers[:8])
        more = "..." if len(alert.line_numbers) > 8 else ""
        print(f"[{alert.severity.name:6}] {alert.rule_id:3} {alert.technique:10} {alert.title}")
        print(f"         {alert.reason} (lines {lines}{more})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
