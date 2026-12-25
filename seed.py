import json
from pathlib import Path

from .database import Base, SessionLocal, engine
from .models import Dish, Restaurant

DATA = Path(__file__).resolve().parent.parent / "dataset"


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def seed():
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        # merge: dobara chalane par duplicate nahi banenge
        for row in load("restaurants.json"):
            db.merge(Restaurant(**row))
        db.flush()
        for row in load("dishes.json"):
            db.merge(Dish(**row))
        db.commit()
        print("Restaurants:", db.query(Restaurant).count())
        print("Dishes:", db.query(Dish).count())


if __name__ == "__main__":
    seed()
