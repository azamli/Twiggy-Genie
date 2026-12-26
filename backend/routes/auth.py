from fastapi import APIRouter, Depends
from pydantic import Field
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import User
from ..schemas import LoginIn, ProfileIn
from ..services import security
from ..services.errors import DomainError

router = APIRouter(prefix="/api/auth", tags=["auth"])


class SignupIn(ProfileIn):
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    password: str = Field(min_length=8, max_length=128)


@router.post("/signup")
def signup(body: SignupIn, db: Session = Depends(get_db)):
    data = body.model_dump(exclude={"password", "email"})
    user = User(email=body.email.lower(), password_hash=security.hash_password(body.password), **data)
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise DomainError("Email already registered", 409)
    return {"token": security.issue_token(db, user)}


@router.post("/login")
def login(body: LoginIn, db: Session = Depends(get_db)):
    user = db.query(User).filter_by(email=body.email.lower()).first()
    if not user or not security.verify_password(body.password, user.password_hash):
        raise DomainError("Wrong email or password", 401)
    return {"token": security.issue_token(db, user)}
