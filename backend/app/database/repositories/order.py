from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.models import Order


class OrderRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def list_all(self) -> list[Order]:
        return list(self.session.scalars(select(Order).order_by(Order.purchase_date.desc())))

    def list_for_customer(self, customer_db_id: int) -> list[Order]:
        stmt = select(Order).where(Order.customer_id == customer_db_id).order_by(Order.purchase_date.desc())
        return list(self.session.scalars(stmt))

    def get_by_order_id(self, order_id: str) -> Order | None:
        return self.session.scalar(select(Order).where(Order.order_id == order_id))

    def save(self, order: Order) -> Order:
        self.session.add(order)
        self.session.commit()
        self.session.refresh(order)
        return order
