from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.models import Customer


class CustomerRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def list_all(self) -> list[Customer]:
        return list(self.session.scalars(select(Customer).order_by(Customer.full_name)))

    def get_by_email(self, email: str) -> Customer | None:
        return self.session.scalar(select(Customer).where(Customer.email == email.lower().strip()))

    def get_by_customer_id(self, customer_id: str) -> Customer | None:
        return self.session.scalar(select(Customer).where(Customer.customer_id == customer_id))

    def get_by_id(self, customer_id: int) -> Customer | None:
        return self.session.get(Customer, customer_id)
