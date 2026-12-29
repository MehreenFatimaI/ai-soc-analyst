"""Write the web overview data of a log as JSON. Usage: python scripts/export_overview.py <log file> <json file>"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from socanalyst.api import OverviewBuilder
from socanalyst.pipeline import TriagePipeline
from socanalyst.privacy import Redactor


def main(args: list[str]) -> int:
    if len(args) != 2:
        print(__doc__)
        return 2

    log_file, json_file = args
    overview = OverviewBuilder(Redactor()).build(os.path.basename(log_file), TriagePipeline().run_file(log_file))
    with open(json_file, "w", encoding="utf-8", newline="\n") as file:
        json.dump(overview, file, indent=2)
        file.write("\n")
    print(f"{len(overview['incidents'])} incident(s) written to {json_file}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
