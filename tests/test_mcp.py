def rpc(client, headers, method, params=None):
    return client.post("/mcp", json={"jsonrpc": "2.0", "id": 1, "method": method, "params": params or {}},
                       headers={**headers, "Accept": "application/json, text/event-stream"})


def test_needs_token(client):
    assert rpc(client, {}, "tools/list").status_code == 401


def test_all_tools_listed(client, auth):
    tools = rpc(client, auth(), "tools/list").json()["result"]["tools"]
    assert {t["name"] for t in tools} == {
        "search_restaurants", "get_menu", "add_to_cart", "view_cart",
        "preview_order", "place_order", "track_order", "cancel_order"}
    assert all("outputSchema" in t for t in tools)


def test_fake_confirmation_rejected(client, auth):
    call = {"name": "place_order", "arguments": {"confirmation_id": "fake"}}
    assert rpc(client, auth(), "tools/call", call).json()["result"]["isError"]
