from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings

from . import tools


def create_mcp() -> FastMCP:
    mcp = FastMCP(
        "twiggy", stateless_http=True, json_response=True,
        # har request bearer token se check hoti hai; host check deploy par 421 deta hai
        transport_security=TransportSecuritySettings(enable_dns_rebinding_protection=False),
    )
    tools.register(mcp)
    return mcp
