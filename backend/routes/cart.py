from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from ..database import get_db
from ..services import ordering
from ..services.security import current_user

router = APIRouter(prefix="/api/cart", tags=["cart"])


class CartIn(BaseModel):
    dish_id: str
    quantity: int = 1


@router.get("")
def view(user=Depends(current_user), db: Session = Depends(get_db)):
    return ordering.view_cart(db, user)


@router.put("")
def set_item(body: CartIn, user=Depends(current_user), db: Session = Depends(get_db)):
    return ordering.set_cart_item(db, user, body.dish_id, body.quantity)
