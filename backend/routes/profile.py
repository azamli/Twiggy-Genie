from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..schemas import ProfileUpdate
from ..services.security import current_user

router = APIRouter(prefix="/api/profile", tags=["profile"])
FIELDS = ["email", "name", "phone", "diet", "allergens", "city", "budget", "address", "lat", "lng"]


def show(user):
    return {f: getattr(user, f) for f in FIELDS}


@router.get("")
def get_profile(user=Depends(current_user)):
    return show(user)


@router.put("")
def update_profile(body: ProfileUpdate, user=Depends(current_user), db: Session = Depends(get_db)):
    for key, value in body.model_dump().items():
        setattr(user, key, value)
    db.commit()
    return show(user)
