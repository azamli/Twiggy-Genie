import os

os.environ["DATABASE_URL"] = "sqlite:///./test.db"

import pytest
from fastapi.testclient import TestClient

from backend.database import SessionLocal
from backend.main import app
from backend.models import Dish, Restaurant
from backend.seed import seed


@pytest.fixture(scope="session")
def client():
    seed()
    with TestClient(app) as c:
        yield c


@pytest.fixture
def auth(client):
    def make(diet="nonveg", allergens=()):
        body = {"diet": diet, "allergens": list(allergens), "city": "Bengaluru", "budget": 500}
        token = client.post("/api/eval/token", json=body).json()["token"]
        return {"Authorization": f"Bearer {token}"}
    return make


@pytest.fixture
def dish(client):
    def find(test=lambda d: True, is_open=True):
        with SessionLocal() as db:
            rows = db.query(Dish).join(Restaurant).filter(
                Restaurant.city == "Bengaluru", Restaurant.is_open == is_open).order_by(Dish.id)
            return next((d.id for d in rows if test(d)), None)
    return find


@pytest.fixture
def add(client):
    def put(headers, dish_id, quantity=1):
        return client.put("/api/cart", json={"dish_id": dish_id, "quantity": quantity}, headers=headers)
    return put
