from . import cart, catalog, orders


def register(mcp):
    for module in (catalog, cart, orders):
        module.register(mcp)
