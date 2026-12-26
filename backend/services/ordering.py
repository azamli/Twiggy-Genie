import secrets
from datetime import timedelta, timezone

from sqlalchemy import update
from sqlalchemy.orm import Session

from ..models import CartItem, Dish, Order, Preview, Restaurant
from ..models.order import now
from . import guardrails
from .errors import DomainError

CONFIRM_MINUTES = 5


def _checked_dish(db: Session, user, dish_id: str) -> Dish:
    dish = db.get(Dish, dish_id)
    if not dish:
        raise DomainError("Dish not found", 404)
    restaurant = db.get(Restaurant, dish.restaurant_id)
    if not restaurant.approved or not restaurant.is_open:
        raise DomainError(f"{restaurant.name} is not taking orders")
    if restaurant.city.lower() != user.city.lower():
        raise DomainError(f"{restaurant.name} does not deliver to {user.city}")
    guardrails.check_dish(user, dish)
    return dish


def view_cart(db, user):
    items = []
    for item in db.query(CartItem).filter_by(user_id=user.id).order_by(CartItem.dish_id):
        dish = db.get(Dish, item.dish_id)
        items.append({"dish_id": dish.id, "name": dish.name, "price": dish.price,
                      "quantity": item.quantity, "restaurant_id": dish.restaurant_id})
    return {"items": items, "total": sum(i["price"] * i["quantity"] for i in items)}


def set_cart_item(db, user, dish_id: str, quantity: int):
    """quantity = final quantity. 0 matlab hata do."""
    if not 0 <= quantity <= 50:
        raise DomainError("Quantity must be between 0 and 50")
    item = db.query(CartItem).filter_by(user_id=user.id, dish_id=dish_id).first()
    if quantity == 0:
        if item:
            db.delete(item)
    else:
        dish = _checked_dish(db, user, dish_id)
        if any(i["restaurant_id"] != dish.restaurant_id for i in view_cart(db, user)["items"]):
            raise DomainError("Cart has items from another restaurant. Empty it first.", 409)
        if item:
            item.quantity = quantity
        else:
            db.add(CartItem(user_id=user.id, dish_id=dish_id, quantity=quantity))
    db.commit()
    return view_cart(db, user)


def preview_order(db, user):
    cart = view_cart(db, user)
    if not cart["items"]:
        raise DomainError("Cart is empty")
    for item in cart["items"]:
        _checked_dish(db, user, item["dish_id"])
    preview = Preview(id=secrets.token_urlsafe(12), user_id=user.id, items=cart["items"],
                      total=cart["total"], expires_at=now() + timedelta(minutes=CONFIRM_MINUTES))
    db.add(preview)
    db.commit()
    return {"confirmation_id": preview.id, **cart,
            "needs_extra_confirmation": cart["total"] > guardrails.BIG_ORDER,
            "over_budget": cart["total"] > user.budget,
            "expires_in_seconds": CONFIRM_MINUTES * 60}


def place_order(db, user, confirmation_id: str, confirm_large: bool = False):
    preview = db.get(Preview, confirmation_id)
    if not preview or preview.user_id != user.id or preview.used:
        raise DomainError("Invalid confirmation id. Preview the order again.")
    expires = preview.expires_at.replace(tzinfo=timezone.utc)
    if expires < now():
        raise DomainError("Confirmation expired. Preview the order again.")
    if view_cart(db, user)["items"] != preview.items:
        raise DomainError("Cart or price changed. Preview the order again.", 409)
    for item in preview.items:
        _checked_dish(db, user, item["dish_id"])
    guardrails.check_big_order(preview.total, confirm_large)

    # ek confirmation id se sirf ek order, chahe do request saath aayein
    claimed = db.execute(update(Preview).where(Preview.id == preview.id, Preview.used.is_(False))
                         .values(used=True))
    if claimed.rowcount != 1:
        raise DomainError("Order already placed", 409)
    order = Order(user_id=user.id, items=preview.items, total=preview.total)
    db.add(order)
    db.query(CartItem).filter_by(user_id=user.id).delete()
    db.commit()
    return order
