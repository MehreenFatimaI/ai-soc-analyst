"""Parse a log, detect attacks and group the alerts into incidents. Usage: python scripts/triage.py <log file>"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from socanalyst.correlation import Correlator
from socanalyst.detection import DetectionEngine
from socanalyst.parsers import LogReader


def main(args: list[str]) -> int:
    if len(args) != 1:
        print(__doc__)
        return 2

    result = LogReader().read_file(args[0])
    alerts = DetectionEngine().run(result.events)
    incidents = Correlator().run(alerts)
    print(f"{len(result.events)} events -> {len(alerts)} alerts -> {len(incidents)} incident(s)\n")
    for incident in incidents:
        print(f"{incident.incident_id} [{incident.severity.name}] {incident.title}")
        for alert in incident.alerts:
            print(f"    {alert.rule_id:3} {alert.technique:10} {alert.title}: {alert.reason}")
        print()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
