import hashlib
import hmac
import secrets

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import User

bearer = HTTPBearer(auto_error=False)


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 600_000)
    return f"{salt.hex()}:{digest.hex()}"


def verify_password(password: str, stored: str | None) -> bool:
    if not stored:
        return False
    salt, digest = stored.split(":")
    check = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 600_000)
    return hmac.compare_digest(check.hex(), digest)


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def issue_token(db: Session, user: User) -> str:
    """Database mein sirf token ka hash rehta hai."""
    token = secrets.token_urlsafe(32)
    user.token_hash = hash_token(token)
    db.commit()
    return token


def current_user(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
) -> User:
    user = None
    if creds:
        user = db.query(User).filter_by(token_hash=hash_token(creds.credentials)).first()
    if not user:
        raise HTTPException(401, "Invalid or missing token")
    return user


def optional_user(
    city: str = "Bengaluru",
    creds: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
) -> User:
    """Visitors can browse. Cart, orders and Genie still need a login."""
    if creds:
        return current_user(creds, db)
    return User(city=city, diet="nonveg", allergens=[], budget=500)
