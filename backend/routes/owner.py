import os
import secrets
from typing import Literal

from fastapi import APIRouter, Depends, Header
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Dish, Restaurant
from ..services.errors import DomainError
from ..services.security import current_user

router = APIRouter(prefix="/api/owner", tags=["owner"])


class DishIn(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    veg_type: Literal["veg", "egg", "nonveg"]
    jain_friendly: bool = False
    spice_level: int = Field(ge=1, le=5)
    allergens: list[str]  # zaroori: allergen na ho to [] bhejo
    price: int = Field(gt=0, le=10000)
    prep_minutes: int = Field(gt=0, le=180)


class RestaurantIn(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    city: str
    cuisine: str
    description: str = Field("", max_length=300)
    lat: float = Field(ge=-90, le=90)
    lng: float = Field(ge=-180, le=180)
    dishes: list[DishIn] = Field(min_length=1, max_length=100)


def next_number(db, model) -> int:
    return max((int(row.id[1:]) for row in db.query(model.id)), default=0) + 1


@router.post("/restaurants")
def add_restaurant(body: RestaurantIn, user=Depends(current_user), db: Session = Depends(get_db)):
    restaurant = Restaurant(
        id=f"R{next_number(db, Restaurant):03d}", **body.model_dump(exclude={"dishes"}),
        rating=0, open_hours="10:00-23:00", is_open=True, price_band=2,
        owner_id=user.id, approved=False,
    )
    db.add(restaurant)
    db.flush()
    start = next_number(db, Dish)
    for i, dish in enumerate(body.dishes):
        db.add(Dish(id=f"D{start + i:04d}", restaurant_id=restaurant.id, rating=0, **dish.model_dump()))
    db.commit()
    return {"restaurant_id": restaurant.id, "status": "pending approval"}


@router.post("/restaurants/{restaurant_id}/approve")
def approve(restaurant_id: str, x_admin_key: str = Header(""), db: Session = Depends(get_db)):
    key = os.getenv("ADMIN_KEY", "")
    if not key or not secrets.compare_digest(x_admin_key.encode(), key.encode()):
        raise DomainError("Admin only", 403)
    restaurant = db.get(Restaurant, restaurant_id)
    if not restaurant:
        raise DomainError("Restaurant not found", 404)
    restaurant.approved = True
    db.commit()
    return {"restaurant_id": restaurant_id, "status": "approved"}
