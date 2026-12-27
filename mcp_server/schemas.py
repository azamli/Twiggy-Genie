"""MCP tools ke typed output."""
from pydantic import BaseModel


class RestaurantHit(BaseModel):
    id: str
    name: str
    cuisine: str
    rating: float
    eta_minutes: int
    matching_dishes: int


class DishHit(BaseModel):
    id: str
    name: str
    price: int
    veg_type: str
    rating: float
    restaurant: str
    eta_minutes: int


class SearchResult(BaseModel):
    restaurants: list[RestaurantHit] = []
    dishes: list[DishHit] = []
    cheapest_over_budget: list[DishHit] = []


class MenuDish(BaseModel):
    id: str
    name: str
    price: int
    veg_type: str
    spice_level: int
    allergens: list[str]
    rating: float
    eta_minutes: int
    blocked_reason: str | None


class Menu(BaseModel):
    id: str
    name: str
    is_open: bool
    dishes: list[MenuDish]


class CartLine(BaseModel):
    dish_id: str
    name: str
    price: int
    quantity: int
    restaurant_id: str


class Cart(BaseModel):
    items: list[CartLine]
    total: int


class PreviewResult(Cart):
    confirmation_id: str
    needs_extra_confirmation: bool
    over_budget: bool
    expires_in_seconds: int


class OrderStatus(BaseModel):
    order_id: int
    status: str
    total: int
    items: list[CartLine]
