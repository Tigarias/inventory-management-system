from sqlalchemy import String, Integer, ForeignKey, Enum, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
import enum
from models.base import Base
from datetime import datetime


class MovementType(enum.Enum):
    ENTRY = "entry" # entrada de estoque
    EXIT = "exit" # saída de estoque
    ADJUST = "adjust" # ajuste de estoque

class StockLog(Base):
    __tablename__ = "stock_logs"

    id: Mapped[int] = mapped_column(primary_key=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"))
    movement_type: Mapped[MovementType] = mapped_column(
        Enum(MovementType), nullable=False
    )

    quantity_delta: Mapped[int] = mapped_column(Integer, nullable=False)
    quantity_before: Mapped[int] = mapped_column(Integer)
    quantity_after: Mapped[int] = mapped_column(Integer)
    reason: Mapped[str | None] = mapped_column(String(500))
    created_at: Mapped[datetime] = mapped_column(default=func.now())

    product: Mapped["Product"] = relationship(back_populates="stock_logs")