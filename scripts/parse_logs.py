"""Parse a log file and print a short summary. Usage: python scripts/parse_logs.py <log file>"""

import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from socanalyst.parsers import LogReader


def main(args: list[str]) -> int:
    if len(args) != 1:
        print(__doc__)
        return 2

    result = LogReader().read_file(args[0])
    print(f"{len(result.events)} events parsed, {len(result.skipped_lines)} lines skipped.\n")
    for (source, action), count in sorted(Counter((e.source, e.action) for e in result.events).items()):
        print(f"  {source:5} {action:15} {count}")

    top_ips = Counter(event.src_ip for event in result.events if event.src_ip).most_common(5)
    print("\nTop source IPs:")
    for ip, count in top_ips:
        print(f"  {ip:16} {count}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
