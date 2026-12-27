from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Dish
from ..services import guardrails, ordering
from ..services.security import current_user

router = APIRouter(prefix="/api/cart", tags=["cart"])


class CartIn(BaseModel):
    dish_id: str
    quantity: int = 1


@router.get("")
def view(user=Depends(current_user), db: Session = Depends(get_db)):
    return ordering.view_cart(db, user)


@router.get("/checks")
def checks(user=Depends(current_user), db: Session = Depends(get_db)):
    cart = ordering.view_cart(db, user)
    problems = [p for i in cart["items"] if (p := guardrails.problem(user, db.get(Dish, i["dish_id"])))]
    return {"problems": problems, "diet": user.diet, "allergens": user.allergens,
            "city": user.city, "budget": user.budget}


@router.put("")
def set_item(body: CartIn, user=Depends(current_user), db: Session = Depends(get_db)):
    return ordering.set_cart_item(db, user, body.dish_id, body.quantity)
