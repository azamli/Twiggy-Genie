from sqlalchemy import JSON
from sqlalchemy.orm import Mapped, mapped_column

from ..database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(unique=True, index=True)
    name: Mapped[str | None]
    phone: Mapped[str | None]
    password_hash: Mapped[str | None]
    token_hash: Mapped[str | None] = mapped_column(unique=True, index=True)
    address: Mapped[str | None]
    city: Mapped[str]
    lat: Mapped[float | None]
    lng: Mapped[float | None]
    diet: Mapped[str] = mapped_column(default="nonveg")
    allergens: Mapped[list] = mapped_column(JSON, default=list)
    budget: Mapped[int] = mapped_column(default=500)
