from mcp.server.fastmcp import Context

from backend.services import ordering

from ..auth import session
from ..schemas import Cart


def register(mcp):
    @mcp.tool()
    def add_to_cart(ctx: Context, dish_id: str, quantity: int = 1) -> Cart:
        """Set the FINAL quantity of a dish in the cart. quantity=0 removes it.
        To swap a dish, set the old one to 0 and add the new one."""
        with session(ctx) as (db, user):
            return Cart(**ordering.set_cart_item(db, user, dish_id, quantity))

    @mcp.tool()
    def view_cart(ctx: Context) -> Cart:
        """Current cart and total."""
        with session(ctx) as (db, user):
            return Cart(**ordering.view_cart(db, user))
