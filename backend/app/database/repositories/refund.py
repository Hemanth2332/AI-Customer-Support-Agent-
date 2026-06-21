from datetime import datetime

from sqlalchemy import extract, select
from sqlalchemy.orm import Session

from app.database.models import Refund


class RefundRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def list_for_customer_year(self, customer_db_id: int, year: int) -> list[Refund]:
        stmt = select(Refund).where(
            Refund.customer_id == customer_db_id,
            extract("year", Refund.processed_at) == year,
        )
        return list(self.session.scalars(stmt))

    def create(self, refund: Refund) -> Refund:
        self.session.add(refund)
        self.session.commit()
        self.session.refresh(refund)
        return refund

    def count_for_customer_year(self, customer_db_id: int, year: int) -> int:
        return len(self.list_for_customer_year(customer_db_id, year))

    def recent_for_customer(self, customer_db_id: int) -> list[Refund]:
        stmt = (
            select(Refund)
            .where(Refund.customer_id == customer_db_id)
            .order_by(Refund.processed_at.desc())
        )
        return list(self.session.scalars(stmt))
