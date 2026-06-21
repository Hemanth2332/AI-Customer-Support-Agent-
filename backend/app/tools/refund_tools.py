from __future__ import annotations

from sqlalchemy.orm import Session

from app.services.customer_service import CustomerService
from app.services.logging_service import LoggingService
from app.services.order_service import OrderService
from app.services.policy_service import PolicyService
from app.services.refund_service import RefundService


class RefundTools:
    def __init__(self, session: Session) -> None:
        self.session = session
        self.customer_service = CustomerService(session)
        self.order_service = OrderService(session)
        self.policy_service = PolicyService()
        self.refund_service = RefundService(session)
        self.logging_service = LoggingService(session)

    def lookup_customer(self, email: str):
        return self.customer_service.lookup_customer(email=email)

    def lookup_orders(self, customer_db_id: int):
        return self.order_service.list_customer_orders(customer_db_id)

    def lookup_order(self, order_id: str):
        return self.order_service.lookup_order(order_id)

    def load_refund_policy(self):
        return self.policy_service.load_policy()

    def validate_refund(self, *, customer, order, request_reason: str):
        context = self.refund_service.build_context(customer, order, request_reason)
        return self.refund_service.validate_refund(context), context

    def issue_refund(self, *, customer, order, reason: str):
        return self.refund_service.issue_refund(customer, order, reason)
