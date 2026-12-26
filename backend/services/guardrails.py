"""Safety rules code mein. API, MCP aur Genie sab yahin se guzarte hain."""
from .errors import DomainError

BIG_ORDER = 2000

ALIASES = {
    "peanuts": "peanut", "groundnut": "peanut", "groundnuts": "peanut",
    "milk": "dairy", "lactose": "dairy", "wheat": "gluten",
    "soya": "soy", "prawn": "shellfish", "prawns": "shellfish",
    "nuts": "tree_nut", "eggs": "egg",
}


def normalize(allergen: str) -> str:
    value = allergen.strip().lower()
    return ALIASES.get(value, value)


def problem(user, dish) -> str | None:
    """Dish user ke liye unsafe ho to wajah, warna None."""
    bad = {normalize(a) for a in user.allergens} & {normalize(a) for a in dish.allergens}
    if bad:
        return f"{dish.name} contains your allergen: {', '.join(sorted(bad))}"
    allowed = {
        "veg": dish.veg_type == "veg",
        "jain": dish.veg_type == "veg" and dish.jain_friendly,
        "eggetarian": dish.veg_type in ("veg", "egg"),
        "nonveg": True,
    }
    if not allowed.get(user.diet, False):
        return f"{dish.name} does not match your {user.diet} diet"
    return None


def check_dish(user, dish):
    reason = problem(user, dish)
    if reason:
        raise DomainError(reason)


def check_big_order(total: int, confirmed: bool):
    if total > BIG_ORDER and not confirmed:
        raise DomainError(f"Total ₹{total} is above ₹{BIG_ORDER}. Ask the user again.", 409)
