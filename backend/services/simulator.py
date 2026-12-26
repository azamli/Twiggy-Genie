"""Status time se nikalta hai, isliye server restart hone par bhi sahi rehta hai."""
import os
from datetime import timezone

from ..models import Order
from ..models.order import now
from .errors import DomainError

STAGES = ["PLACED", "ACCEPTED", "PREPARING", "OUT_FOR_DELIVERY", "DELIVERED"]
STEP_SECONDS = int(os.getenv("STEP_SECONDS", "30"))


def _get(db, user, order_id: int) -> Order:
    order = db.get(Order, order_id)
    if not order or order.user_id != user.id:
        raise DomainError("Order not found", 404)
    return order


def track(db, user, order_id: int):
    order = _get(db, user, order_id)
    if order.status != "CANCELLED":
        seconds = (now() - order.created_at.replace(tzinfo=timezone.utc)).total_seconds()
        order.status = STAGES[min(int(seconds // STEP_SECONDS), len(STAGES) - 1)]
        db.commit()
    return {"order_id": order.id, "status": order.status, "total": order.total, "items": order.items}


def cancel(db, user, order_id: int):
    if track(db, user, order_id)["status"] not in ("PLACED", "ACCEPTED"):
        raise DomainError("This order can no longer be cancelled", 409)
    _get(db, user, order_id).status = "CANCELLED"
    db.commit()
    return track(db, user, order_id)
