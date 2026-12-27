from contextlib import contextmanager

from mcp.server.fastmcp import Context

from backend.database import SessionLocal
from backend.models import User
from backend.services.security import hash_token


def user_for_header(db, header: str) -> User | None:
    scheme, _, token = header.partition(" ")
    if scheme.lower() != "bearer" or not token:
        return None
    return db.query(User).filter_by(token_hash=hash_token(token)).first()


@contextmanager
def session(ctx: Context):
    """Har tool call ke liye db aur us token ka user."""
    header = ctx.request_context.request.headers.get("authorization", "")
    with SessionLocal() as db:
        user = user_for_header(db, header)
        if not user:
            raise ValueError("Invalid or missing token")
        yield db, user


class RequireToken:
    """Bina valid token ke /mcp par 401."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http" and scope["path"].startswith("/mcp"):
            header = dict(scope["headers"]).get(b"authorization", b"").decode()
            with SessionLocal() as db:
                valid = user_for_header(db, header) is not None
            if not valid:
                await send({"type": "http.response.start", "status": 401,
                            "headers": [(b"www-authenticate", b"Bearer")]})
                await send({"type": "http.response.body", "body": b"Invalid or missing token"})
                return
        await self.app(scope, receive, send)
