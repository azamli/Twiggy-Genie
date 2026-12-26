from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Order
from ..services import ordering, simulator
from ..services.security import current_user

router = APIRouter(prefix="/api/orders", tags=["orders"])


class PlaceIn(BaseModel):
    confirmation_id: str
    confirm_large: bool = False


@router.post("/preview")
def preview(user=Depends(current_user), db: Session = Depends(get_db)):
    return ordering.preview_order(db, user)


@router.post("")
def place(body: PlaceIn, user=Depends(current_user), db: Session = Depends(get_db)):
    order = ordering.place_order(db, user, body.confirmation_id, body.confirm_large)
    return simulator.track(db, user, order.id)


@router.get("/{order_id}")
def track(order_id: int, user=Depends(current_user), db: Session = Depends(get_db)):
    return simulator.track(db, user, order_id)


@router.post("/{order_id}/cancel")
def cancel(order_id: int, user=Depends(current_user), db: Session = Depends(get_db)):
    return simulator.cancel(db, user, order_id)


@router.get("")
def history(user=Depends(current_user), db: Session = Depends(get_db)):
    rows = db.query(Order.id).filter_by(user_id=user.id).order_by(Order.id.desc()).limit(20)
    return [simulator.track(db, user, row.id) for row in rows]
