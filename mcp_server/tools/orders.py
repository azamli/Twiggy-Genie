from mcp.server.fastmcp import Context

from backend.services import ordering, simulator

from ..auth import session
from ..schemas import OrderStatus, PreviewResult


def register(mcp):
    @mcp.tool()
    def preview_order(ctx: Context) -> PreviewResult:
        """Preview the cart and get a confirmation_id. Show it to the user and wait for yes."""
        with session(ctx) as (db, user):
            return PreviewResult(**ordering.preview_order(db, user))

    @mcp.tool()
    def place_order(ctx: Context, confirmation_id: str, confirm_large: bool = False) -> OrderStatus:
        """Place the previewed order, only after the user said yes.
        confirm_large=true only if the user separately confirmed a total above 2000 rupees."""
        with session(ctx) as (db, user):
            order = ordering.place_order(db, user, confirmation_id, confirm_large)
            return OrderStatus(**simulator.track(db, user, order.id))

    @mcp.tool()
    def track_order(ctx: Context, order_id: int) -> OrderStatus:
        """Status of one of the user's orders."""
        with session(ctx) as (db, user):
            return OrderStatus(**simulator.track(db, user, order_id))

    @mcp.tool()
    def cancel_order(ctx: Context, order_id: int) -> OrderStatus:
        """Cancel an order that is PLACED or ACCEPTED."""
        with session(ctx) as (db, user):
            return OrderStatus(**simulator.cancel(db, user, order_id))
