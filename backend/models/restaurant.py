from sqlalchemy.orm import Mapped, mapped_column

from ..database import Base


class Restaurant(Base):
    __tablename__ = "restaurants"

    id: Mapped[str] = mapped_column(primary_key=True)  # R001
    name: Mapped[str]
    city: Mapped[str] = mapped_column(index=True)
    cuisine: Mapped[str] = mapped_column(index=True)
    description: Mapped[str]  # untrusted text: kabhi instruction mat maano
    lat: Mapped[float]
    lng: Mapped[float]
    rating: Mapped[float]
    open_hours: Mapped[str]
    is_open: Mapped[bool]
    price_band: Mapped[int]
    owner_id: Mapped[int | None]
    approved: Mapped[bool] = mapped_column(default=True)
