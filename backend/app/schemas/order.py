from datetime import date

from app.schemas.common import ORMModel


class OrderRead(ORMModel):
    id: int
    order_id: str
    customer_id: int
    product_name: str
    product_type: str
    quantity: int
    price: float
    purchase_date: date
    delivery_date: date | None
    order_status: str
    damaged: bool
    refunded: bool
