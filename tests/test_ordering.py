def preview(client, headers):
    return client.post("/api/orders/preview", headers=headers).json()["confirmation_id"]


def place(client, headers, cid, **extra):
    return client.post("/api/orders", json={"confirmation_id": cid, **extra}, headers=headers)


def test_confirmation_id_rules(client, auth, dish, add):
    mine, other = auth(), auth()
    add(mine, dish())
    assert place(client, mine, "fake").status_code == 400
    cid = preview(client, mine)
    assert place(client, other, cid).status_code == 400
    assert place(client, mine, cid).status_code == 200
    assert place(client, mine, cid).status_code == 400


def test_changed_cart_needs_new_preview(client, auth, dish, add):
    h, item = auth(), dish()
    add(h, item)
    cid = preview(client, h)
    add(h, item, 2)
    assert place(client, h, cid).status_code == 409


def test_big_order(client, auth, dish, add):
    h = auth()
    add(h, dish(lambda d: d.price > 100), 25)
    cid = preview(client, h)
    assert place(client, h, cid).status_code == 409
    assert place(client, h, cid, confirm_large=True).status_code == 200


def test_cancel_and_privacy(client, auth, dish, add):
    mine, other = auth(), auth()
    add(mine, dish())
    oid = place(client, mine, preview(client, mine)).json()["order_id"]
    assert client.get(f"/api/orders/{oid}", headers=other).status_code == 404
    assert client.post(f"/api/orders/{oid}/cancel", headers=mine).json()["status"] == "CANCELLED"
