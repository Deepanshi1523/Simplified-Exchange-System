from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from .database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)

    orders = relationship("Order", back_populates="user")


class Instrument(Base):
    __tablename__ = "instruments"

    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String, unique=True, index=True, nullable=False)
    last_price = Column(Float, default=0.0)

    orders = relationship("Order", back_populates="instrument")


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    instrument_id = Column(Integer, ForeignKey("instruments.id"), nullable=False)
    side = Column(String, nullable=False)               # "BUY" | "SELL"
    price = Column(Float, nullable=False)
    quantity = Column(Integer, nullable=False)
    remaining_qty = Column(Integer, nullable=False)
    status = Column(String, default="OPEN")             # OPEN | PARTIAL | FILLED | CANCELLED
    timestamp = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="orders")
    instrument = relationship("Instrument", back_populates="orders")

    # separate relationships so SQLAlchemy isn't ambiguous
    buy_trades = relationship(
        "Trade",
        back_populates="buy_order",
        foreign_keys="Trade.buy_order_id",
    )
    sell_trades = relationship(
        "Trade",
        back_populates="sell_order",
        foreign_keys="Trade.sell_order_id",
    )


class Trade(Base):
    __tablename__ = "trades"

    id = Column(Integer, primary_key=True, index=True)
    buy_order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)
    sell_order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)
    instrument_id = Column(Integer, ForeignKey("instruments.id"), nullable=False) 
    price = Column(Float, nullable=False)
    quantity = Column(Integer, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)

    buy_order = relationship(
        "Order", back_populates="buy_trades", foreign_keys=[buy_order_id]
    )
    sell_order = relationship(
        "Order", back_populates="sell_trades", foreign_keys=[sell_order_id]
    )
    # instrument = relationship("Instrument")