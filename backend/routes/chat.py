import json
import logging
import os

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from fastapi.security import HTTPAuthorizationCredentials
from pydantic import BaseModel, Field

from genie import graph
from genie.agent import LLMError

from ..services.errors import DomainError
from ..services.security import bearer, current_user

router = APIRouter(prefix="/api/chat", tags=["chat"])


class ChatIn(BaseModel):
    message: str = Field(min_length=1, max_length=1000)


@router.post("")
async def chat(body: ChatIn, user=Depends(current_user),
               creds: HTTPAuthorizationCredentials = Depends(bearer)):
    """Server-sent events: tool calls aur aakhri jawab."""
    if not os.getenv("LLM_API_KEY"):
        raise DomainError("Set LLM_BASE_URL, LLM_API_KEY and LLM_MODEL", 503)

    async def events():
        try:
            async for event in graph.run(user, creds.credentials, body.message):
                yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"
        except LLMError as exc:
            logging.error("%s", exc)
            yield f"data: {json.dumps({'type': 'error', 'text': str(exc)})}\n\n"
        except Exception:
            logging.exception("Genie failed")
            yield f"data: {json.dumps({'type': 'error', 'text': 'Genie could not answer. Check the backend terminal.'})}\n\n"

    return StreamingResponse(events(), media_type="text/event-stream")
