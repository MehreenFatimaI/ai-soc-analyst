from fastapi import APIRouter, Depends, FastAPI, HTTPException, Request
from fastapi.concurrency import run_in_threadpool

from socanalyst.api.access import ApiKeyGuard
from socanalyst.api.assistant import AiService, AnswerRequest, ReviewRequest
from socanalyst.api.overview import OverviewBuilder
from socanalyst.assistant import AlertReview, ShortAnswer
from socanalyst.llm import ModelCatalog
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


def create_app(analysis: LogAnalysis | None = None, ai: AiService | None = None,
               api_key: str | None = None) -> FastAPI:
    analysis = analysis or LogAnalysis(TriagePipeline(), OverviewBuilder(Redactor()))
    ai = ai or AiService(ModelCatalog.from_environment(), Redactor())
    app = FastAPI(title="TraceWard AI API", version="1")
    protected = APIRouter(prefix="/v1", dependencies=[Depends(ApiKeyGuard(api_key))])

    @app.get("/health")
    def health() -> dict:
        return {"status": "ok"}

    @protected.post("/analyses")
    async def analyse_log(request: Request) -> dict:
        return await analysis.handle(request)

    @protected.get("/models")
    def list_models() -> list[dict]:
        return ai.models()

    @protected.post("/reviews")
    def review_alerts(request: ReviewRequest) -> AlertReview:
        return ai.review(request)

    @protected.post("/answers")
    def answer_question(request: AnswerRequest) -> ShortAnswer:
        return ai.answer(request)

    app.include_router(protected)
    return app
