from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..services import search
from ..services.security import optional_user

router = APIRouter(prefix="/api/restaurants", tags=["restaurants"])


@router.get("")
def list_restaurants(cuisine: str | None = None, veg: bool = False, max_price: int | None = None,
                     min_rating: float | None = None, max_eta: int | None = None,
                     user=Depends(optional_user), db: Session = Depends(get_db)):
    return search.search(db, user, cuisine, veg, max_price, min_rating, max_eta)


@router.get("/dishes")
def find_dishes(q: str, veg: bool = False, user=Depends(optional_user), db: Session = Depends(get_db)):
    return search.search_dishes(db, user, q, veg)


@router.get("/{restaurant_id}/menu")
def get_menu(restaurant_id: str, user=Depends(optional_user), db: Session = Depends(get_db)):
    return search.menu(db, user, restaurant_id)
