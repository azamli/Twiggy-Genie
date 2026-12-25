from datetime import datetime, timezone

from sqlalchemy import JSON, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from ..database import Base


def now():
    return datetime.now(timezone.utc)


class Preview(Base):
    """preview_order ka confirmation id. place_order isi ko check karega."""

    __tablename__ = "previews"

    id: Mapped[str] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    items: Mapped[list] = mapped_column(JSON)
    total: Mapped[int]
    expires_at: Mapped[datetime]
    used: Mapped[bool] = mapped_column(default=False)


class Order(Base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    items: Mapped[list] = mapped_column(JSON)
    total: Mapped[int]
    status: Mapped[str] = mapped_column(default="PLACED")
    created_at: Mapped[datetime] = mapped_column(default=now)
