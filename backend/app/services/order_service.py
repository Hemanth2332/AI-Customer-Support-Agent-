from sqlalchemy.orm import Session

from app.database.models import Order
from app.database.repositories.order import OrderRepository


class OrderService:
    def __init__(self, session: Session) -> None:
        self.repository = OrderRepository(session)

    def list_orders(self) -> list[Order]:
        return self.repository.list_all()

    def list_customer_orders(self, customer_db_id: int) -> list[Order]:
        return self.repository.list_for_customer(customer_db_id)

    def lookup_order(self, order_id: str) -> Order | None:
        return self.repository.get_by_order_id(order_id)

    def mark_refunded(self, order: Order) -> Order:
        order.refunded = True
        return self.repository.save(order)
