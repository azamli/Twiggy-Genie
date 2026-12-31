from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from mcp_server.auth import RequireToken
from mcp_server.server import create_mcp

from . import models  # noqa: F401  (tables register karne ke liye)
from . import metrics
from .database import Base, add_missing_columns, engine
from .routes import auth, cart, chat, eval, orders, owner, profile, restaurants
from .services.errors import DomainError


mcp = create_mcp()
mcp_app = mcp.streamable_http_app()


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)
    add_missing_columns()
    async with mcp.session_manager.run():
        yield


app = FastAPI(title="Twiggy Genie API", lifespan=lifespan)
app.add_middleware(RequireToken)
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"],
                   allow_methods=["*"], allow_headers=["*"])

for module in (auth, eval, profile, restaurants, cart, orders, chat, owner):
    app.include_router(module.router)


app.middleware("http")(metrics.record)
app.include_router(metrics.router)


@app.exception_handler(DomainError)
def domain_error(request: Request, exc: DomainError):
    return JSONResponse({"detail": exc.message}, status_code=exc.status)


@app.get("/health")
def health():
    return {"status": "ok"}


# Deploy: serve the built React app from the same service (run `npm run build` first)
DIST = Path(__file__).resolve().parent.parent / "frontend" / "dist"
if DIST.is_dir():
    app.mount("/assets", StaticFiles(directory=DIST / "assets"), name="assets")
    if (DIST / "food").is_dir():
        app.mount("/food", StaticFiles(directory=DIST / "food"), name="food")

    @app.get("/", include_in_schema=False)
    def website():
        return FileResponse(DIST / "index.html")


# sabse aakhir mein: MCP endpoint /mcp par
app.mount("/", mcp_app)
