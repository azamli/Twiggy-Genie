import secrets


def test_signup_and_login(client):
    user = {"email": f"{secrets.token_hex(4)}@b.com", "password": "password123",
            "diet": "veg", "city": "Pune"}
    assert client.post("/api/auth/signup", json=user).status_code == 200
    assert client.post("/api/auth/signup", json=user).status_code == 409
    assert client.post("/api/auth/login", json=user).status_code == 200
    wrong = {**user, "password": "wrong-password"}
    assert client.post("/api/auth/login", json=wrong).status_code == 401


def test_protected_routes_need_token(client):
    assert client.get("/api/cart").status_code == 401


def test_carts_are_private(client, auth, dish, add):
    mine, other = auth(), auth()
    add(mine, dish())
    assert client.get("/api/cart", headers=other).json()["items"] == []


def test_visitors_can_browse_but_not_order(client):
    assert client.get("/api/restaurants?city=Pune").status_code == 200
    assert client.post("/api/orders/preview").status_code == 401
