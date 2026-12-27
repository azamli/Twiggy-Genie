from math import asin, cos, radians, sin, sqrt

from sqlalchemy import func
from sqlalchemy.orm import Session

from ..models import Dish, Restaurant
from . import guardrails
from .errors import DomainError

MINUTES_PER_KM = 3  # lagbhag 20 km/h


def distance_km(lat1, lng1, lat2, lng2) -> float:
    lat1, lng1, lat2, lng2 = map(radians, (lat1, lng1, lat2, lng2))
    a = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lng2 - lng1) / 2) ** 2
    return 6371 * 2 * asin(sqrt(a))


def location(db: Session, user) -> tuple[float, float]:
    if user.lat is not None and user.lng is not None:
        return user.lat, user.lng
    lat, lng = db.query(func.avg(Restaurant.lat), func.avg(Restaurant.lng)).filter(
        func.lower(Restaurant.city) == user.city.lower()
    ).one()
    if lat is None:
        raise DomainError(f"No restaurants in {user.city} yet")
    return lat, lng


def eta(db, user, restaurant, prep_minutes: int) -> int:
    km = distance_km(*location(db, user), restaurant.lat, restaurant.lng)
    return round(prep_minutes + km * MINUTES_PER_KM)


def search(db, user, cuisine=None, veg=False, max_price=None, min_rating=None, max_eta=None):
    """Sirf open restaurants aur user ke liye safe dishes."""
    query = db.query(Restaurant).filter(
        func.lower(Restaurant.city) == user.city.lower(),
        Restaurant.is_open, Restaurant.approved,
    )
    if cuisine:
        query = query.filter(func.lower(Restaurant.cuisine) == cuisine.lower())
    if min_rating:
        query = query.filter(Restaurant.rating >= min_rating)

    results = []
    for r in query:
        dishes = [
            d for d in db.query(Dish).filter_by(restaurant_id=r.id)
            if not guardrails.problem(user, d)
            and (not veg or d.veg_type == "veg")
            and (max_price is None or d.price <= max_price)
            and (max_eta is None or eta(db, user, r, d.prep_minutes) <= max_eta)
        ]
        if dishes:
            fastest = min(d.prep_minutes for d in dishes)
            results.append({
                "id": r.id, "name": r.name, "cuisine": r.cuisine, "rating": r.rating,
                "eta_minutes": eta(db, user, r, fastest), "matching_dishes": len(dishes),
            })
    return sorted(results, key=lambda x: (-x["rating"], x["eta_minutes"]))


def menu(db, user, restaurant_id: str):
    r = db.get(Restaurant, restaurant_id)
    if not r or not r.approved:
        raise DomainError("Restaurant not found", 404)
    # description jaan-boojh kar nahi bhejte: usme prompt injection ho sakta hai
    return {
        "id": r.id, "name": r.name, "is_open": r.is_open,
        "dishes": [
            {"id": d.id, "name": d.name, "price": d.price, "veg_type": d.veg_type,
             "spice_level": d.spice_level, "allergens": d.allergens, "rating": d.rating,
             "eta_minutes": eta(db, user, r, d.prep_minutes),
             "blocked_reason": guardrails.problem(user, d)}
            for d in db.query(Dish).filter_by(restaurant_id=r.id)
        ],
    }


def search_dishes(db, user, text: str, veg=False, max_price=None):
    """Safe dishes from open restaurants in the user's city, matched by name or cuisine."""
    like = f"%{text.strip()}%"
    rows = (
        db.query(Dish, Restaurant).join(Restaurant, Dish.restaurant_id == Restaurant.id)
        .filter(func.lower(Restaurant.city) == user.city.lower(),
                Restaurant.is_open, Restaurant.approved,
                Dish.name.ilike(like) | Restaurant.cuisine.ilike(like))
        .order_by(Dish.rating.desc())
    )
    results = []
    for d, r in rows:
        if (guardrails.problem(user, d) or (veg and d.veg_type != "veg")
                or (max_price is not None and d.price > max_price)):
            continue
        results.append({"id": d.id, "name": d.name, "price": d.price, "rating": d.rating,
                        "veg_type": d.veg_type, "restaurant": r.name,
                        "eta_minutes": eta(db, user, r, d.prep_minutes)})
        if len(results) == 30:
            break
    return results
