import secrets

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import User
from ..schemas import ProfileIn
from ..services import security

router = APIRouter(prefix="/api/eval", tags=["eval"])


@router.post("/token")
def eval_token(body: ProfileIn, db: Session = Depends(get_db)):
    user = User(email=f"eval-{secrets.token_hex(8)}@test.local", **body.model_dump())
    db.add(user)
    return {"token": security.issue_token(db, user)}
