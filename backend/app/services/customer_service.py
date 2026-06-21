from sqlalchemy.orm import Session

from app.database.models import Customer
from app.database.repositories.customer import CustomerRepository


class CustomerService:
    def __init__(self, session: Session) -> None:
        self.repository = CustomerRepository(session)

    def list_customers(self) -> list[Customer]:
        return self.repository.list_all()

    def lookup_customer(self, *, email: str | None = None, customer_id: str | None = None) -> Customer | None:
        if email:
            return self.repository.get_by_email(email)
        if customer_id:
            return self.repository.get_by_customer_id(customer_id)
        return None
