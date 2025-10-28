from datetime import datetime
from enum import Enum
from typing import Annotated

from pydantic import BaseModel, StringConstraints


class OrderSide(str, Enum):
    BUY = "BUY"
    SELL = "SELL"


class UserCreate(BaseModel):
    username: Annotated[str, StringConstraints(min_length=3)]
    password: Annotated[str, StringConstraints(min_length=4)]


class UserResponse(BaseModel):
    id: int
    username: str

    class Config:
        from_attributes = True


class InstrumentCreate(BaseModel):
    symbol: Annotated[str, StringConstraints(min_length=1)]


class InstrumentResponse(BaseModel):
    id: int
    symbol: str
    last_price: float

    class Config:
        from_attributes = True


class OrderCreate(BaseModel):
    instrument_id: int
    side: OrderSide
    price: float
    quantity: int


class OrderResponse(BaseModel):
    id: int
    instrument_id: int 
    side: str
    price: float
    quantity: int
    remaining_qty: int
    status: str
    timestamp: datetime

    class Config:
        from_attributes = True


class TradeResponse(BaseModel):
    id: int
    instrument_id: int
    price: float
    quantity: int
    timestamp: datetime

    class Config:
        from_attributes = True
