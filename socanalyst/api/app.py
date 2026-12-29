from fastapi import FastAPI, HTTPException, Request
from fastapi.concurrency import run_in_threadpool

from socanalyst.api.overview import OverviewBuilder
from socanalyst.pipeline import TriagePipeline
from socanalyst.privacy import Redactor

MAX_LOG_BYTES = 4 * 1024 * 1024


class LogAnalysis:
    """Analyses one log in memory. The log is never written to disk or to the server's own logs."""

    def __init__(self, pipeline: TriagePipeline, builder: OverviewBuilder, max_bytes: int = MAX_LOG_BYTES) -> None:
        self._pipeline = pipeline
        self._builder = builder
        self._max_bytes = max_bytes

    async def handle(self, request: Request) -> dict:
        content = await self._read(request)
        overview = await run_in_threadpool(self._analyse, content)
        if not overview["lines_read"]:
            raise HTTPException(422, "No line in this file could be read.")
        return overview

    async def _read(self, request: Request) -> bytes:
        content = bytearray()
        async for chunk in request.stream():
            content += chunk
            if len(content) > self._max_bytes:
                raise HTTPException(413, f"The log is larger than {self._max_bytes // (1024 * 1024)} MB.")
        return bytes(content)

    def _analyse(self, content: bytes) -> dict:
        lines = content.decode("utf-8-sig", errors="replace").splitlines()
        return self._builder.build("Uploaded log", self._pipeline.run_lines(lines))


def create_app(analysis: LogAnalysis | None = None) -> FastAPI:
    analysis = analysis or LogAnalysis(TriagePipeline(), OverviewBuilder(Redactor()))
    app = FastAPI(title="TraceWard AI API", version="1")

    @app.get("/health")
    def health() -> dict:
        return {"status": "ok"}

    @app.post("/v1/analyses")
    async def analyse_log(request: Request) -> dict:
        return await analysis.handle(request)

    return app
