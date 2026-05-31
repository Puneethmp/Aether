"""FastAPI application entrypoint."""

from __future__ import annotations

import time
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Response
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest

from orchestrator import __version__
from orchestrator.config import get_settings
from orchestrator.db import close_redis, dispose_engine
from orchestrator.logger import configure_logging, get_logger
from orchestrator.metrics import HTTP_REQUEST_LATENCY, HTTP_REQUESTS
from orchestrator.routes import assets, health


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    configure_logging()
    log = get_logger(__name__)
    log.info("orchestrator.startup", version=__version__, env=get_settings().environment)
    try:
        yield
    finally:
        log.info("orchestrator.shutdown")
        await close_redis()
        await dispose_engine()


app = FastAPI(
    title="Aether Orchestrator",
    description="Asset state machine + event bus for the Aether production pipeline.",
    version=__version__,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url=None,
    openapi_url="/openapi.json",
)


@app.middleware("http")
async def prometheus_middleware(
    request: Request,
    call_next: Callable[[Request], Awaitable[Response]],
) -> Response:
    # Use the route template (e.g. /v1/assets/{asset_id}) not the raw path,
    # so metric cardinality stays bounded.
    start = time.perf_counter()
    response = await call_next(request)
    route = request.scope.get("route")
    path = getattr(route, "path", request.url.path)
    HTTP_REQUEST_LATENCY.labels(request.method, path).observe(time.perf_counter() - start)
    HTTP_REQUESTS.labels(request.method, path, str(response.status_code)).inc()
    return response


app.include_router(health.router)
app.include_router(assets.router)


@app.get("/metrics", include_in_schema=False)
async def metrics() -> Response:
    # Direct route (not a mount) so Prometheus scrapes /metrics with a clean
    # 200 instead of a 307 redirect to /metrics/.
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
