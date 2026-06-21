from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, date, datetime
from uuid import uuid4

from sqlalchemy.orm import Session

from app.database.models import Customer, Order, Refund
from app.database.repositories.refund import RefundRepository
from app.schemas.common import ValidationResult
from app.services.order_service import OrderService
from app.services.policy_service import PolicyService


@dataclass
class RefundContext:
    customer: Customer
    order: Order
    customer_refunds_this_year: int
    policy_rules: list[str]
    request_reason: str


class RefundService:
    def __init__(self, session: Session) -> None:
        self.repository = RefundRepository(session)
        self.order_service = OrderService(session)
        self.policy_service = PolicyService()

    def build_context(self, customer: Customer, order: Order, request_reason: str) -> RefundContext:
        current_year = datetime.now(UTC).year
        return RefundContext(
            customer=customer,
            order=order,
            customer_refunds_this_year=self.repository.count_for_customer_year(customer.id, current_year),
            policy_rules=self.policy_service.extract_rules(),
            request_reason=request_reason,
        )

    def validate_refund(self, context: RefundContext) -> ValidationResult:
        order = context.order
        today = date.today()
        violated: list[str] = []
        satisfied: list[str] = []

        if order.refunded:
            violated.append("Order has already been refunded.")
        else:
            satisfied.append("Order has not been refunded previously.")

        age_days = (today - order.purchase_date).days
        if age_days <= 30:
            satisfied.append("Purchase falls within the 30-day refund window.")
        else:
            violated.append("Purchase exceeds the 30-day refund window.")

        if order.order_status.lower() == "delivered":
            satisfied.append("Order status is Delivered.")
        else:
            violated.append("Only delivered orders are eligible for refunds.")

        if order.product_type.lower() not in {"digital", "gift_card", "subscription"}:
            satisfied.append("Product type is refundable.")
        else:
            violated.append(f"{order.product_type.replace('_', ' ').title()} products are non-refundable.")

        if not order.damaged:
            satisfied.append("Item is not marked as damaged.")
        else:
            violated.append("Damaged items are not eligible under this standard refund policy.")

        if context.customer_refunds_this_year < 3:
            satisfied.append("Customer has not exceeded the annual refund limit.")
        else:
            violated.append("Customer has reached the maximum of three refunds this calendar year.")

        if violated:
            return ValidationResult(
                approved=False,
                status="DENIED",
                reason=violated[0],
                violated_rules=violated,
                satisfied_rules=satisfied,
            )

        return ValidationResult(
            approved=True,
            status="APPROVED",
            reason="The request satisfies the refund policy.",
            violated_rules=[],
            satisfied_rules=satisfied,
        )

    def issue_refund(self, customer: Customer, order: Order, reason: str) -> Refund:
        refund = self.repository.create(
            Refund(
                refund_id=f"REF-{uuid4().hex[:10].upper()}",
                order_id=order.id,
                customer_id=customer.id,
                status="APPROVED",
                reason=reason,
            )
        )
        self.order_service.mark_refunded(order)
        return refund
