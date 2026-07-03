from typing import List
from datetime import datetime
from pydantic import BaseModel

from app.models.order import OrderStatus


class OrderCreate(BaseModel):
    shipping_address: str


class OrderItemOut(BaseModel):
    id: int
    product_id: int
    quantity: int
    price_at_purchase: float

    class Config:
        from_attributes = True


class OrderOut(BaseModel):
    id: int
    total_amount: float
    status: OrderStatus
    shipping_address: str
    created_at: datetime
    items: List[OrderItemOut] = []

    class Config:
        from_attributes = True


class OrderStatusUpdate(BaseModel):
    status: OrderStatus
