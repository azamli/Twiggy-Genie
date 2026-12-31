"""Prometheus metrics, read by Grafana. /metrics needs METRICS_TOKEN."""
import os
import secrets
import time

from fastapi import APIRouter, Header, HTTPException, Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

REQUESTS = Counter("http_requests_total", "HTTP requests", ["method", "path", "status"])
LATENCY = Histogram("http_request_seconds", "Request time", ["path"],
                    buckets=(0.05, 0.1, 0.25, 0.5, 1, 2.5, 5, 10, 30))
TOOL_CALLS = Counter("genie_tool_calls_total", "Genie MCP tool calls", ["tool", "ok"])

router = APIRouter()


async def record(request, call_next):
    start, status = time.perf_counter(), 500
    try:
        response = await call_next(request)
        status = response.status_code
        return response
    finally:
        # route template, not the raw URL, so ids do not create endless series
        route = request.scope.get("route")
        path = getattr(route, "path", "/mcp" if request.url.path == "/mcp" else "other")
        if path != "/metrics":
            REQUESTS.labels(request.method, path, status).inc()
            LATENCY.labels(path).observe(time.perf_counter() - start)


@router.get("/metrics", include_in_schema=False)
def metrics(authorization: str = Header("")):
    token = os.getenv("METRICS_TOKEN", "")
    if not token or not secrets.compare_digest(authorization.encode(), f"Bearer {token}".encode()):
        raise HTTPException(401, "Unauthorized")
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
