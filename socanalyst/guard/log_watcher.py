import os
import time
from collections.abc import Callable

from socanalyst.correlation.tactics import TACTIC_ORDER
from socanalyst.models import Incident
from socanalyst.pipeline import TriagePipeline


class LogWatcher:
    """Follows a growing log file and reports incidents that are new or have become more severe."""

    def __init__(self, path: str, pipeline: TriagePipeline | None = None, max_lines: int = 50_000) -> None:
        self._path = path
        self._pipeline = pipeline or TriagePipeline()
        self._max_lines = max_lines
        self._offset = 0
        self._partial = ""
        self._lines: list[str] = []
        self._seen: dict[str, int] = {}

    def poll(self) -> list[Incident]:
        if not self._read_new_lines():
            return []
        incidents = self._pipeline.run_lines(self._lines).incidents
        fresh = []
        for incident in incidents:
            key = ", ".join(incident.src_ips) or "user " + ", ".join(incident.users)
            level = incident.severity * len(TACTIC_ORDER) + len(incident.tactics)
            if level > self._seen.get(key, 0):
                self._seen[key] = level
                fresh.append(incident)
        return fresh

    def watch(self, on_incidents: Callable[[list[Incident]], None], interval: float = 5.0,
              keep_going: Callable[[], bool] = lambda: True, sleep: Callable[[float], None] = time.sleep) -> None:
        while keep_going():
            fresh = self.poll()
            if fresh:
                on_incidents(fresh)
            sleep(interval)

    def _read_new_lines(self) -> bool:
        if not os.path.exists(self._path):
            return False
        size = os.path.getsize(self._path)
        if size < self._offset:
            # The file was rotated or truncated: start again from the top.
            self._offset, self._partial, self._lines = 0, "", []
        if size == self._offset:
            return False
        with open(self._path, "rb") as file:
            file.seek(self._offset)
            data = file.read()
        self._offset += len(data)
        text = self._partial + data.decode("utf-8", errors="replace")
        *complete, self._partial = text.split("\n")
        if not complete:
            return False
        self._lines = (self._lines + complete)[-self._max_lines:]
        return True
