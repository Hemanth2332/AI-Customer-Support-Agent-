from __future__ import annotations

import random
from datetime import UTC, date, datetime, timedelta
from uuid import uuid4

from sqlalchemy import select

from app.database.models import Customer, Order, Refund
from app.database.session import Base, SessionLocal, engine


FIRST_NAMES = [
    "John",
    "Ava",
    "Mia",
    "Elijah",
    "Sophia",
    "Noah",
    "Liam",
    "Isabella",
    "Emma",
    "Lucas",
    "Amelia",
    "Harper",
    "Ethan",
    "Olivia",
    "Mason",
]
LAST_NAMES = [
    "Carter",
    "Nguyen",
    "Patel",
    "Brooks",
    "Bennett",
    "Kim",
    "Reed",
    "Torres",
    "Hayes",
    "Flores",
]
PRODUCTS = [
    ("Wireless Earbuds", "physical"),
    ("Coffee Grinder", "physical"),
    ("Project Management Course", "digital"),
    ("Streaming Subscription", "subscription"),
    ("Gift Card", "gift_card"),
    ("Standing Desk Lamp", "physical"),
    ("Mechanical Keyboard", "physical"),
    ("Photo Editing Suite", "digital"),
]
MEMBERSHIPS = ["standard", "silver", "gold", "platinum"]
ORDER_STATUSES = ["Delivered", "Pending", "Shipped"]
DEMO_APPROVAL_ORDER_ID = "ORD-DEMO-APPROVED"
DEMO_APPROVAL_EMAIL = "ava.nguyen@test.com"


def reset_database() -> None:
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def seed() -> None:
    reset_database()
    seed_if_empty(force=False)


def seed_if_empty(*, force: bool = False) -> bool:
    session = SessionLocal()
    if not force:
        existing_customer = session.scalar(select(Customer.id).limit(1))
        if existing_customer is not None:
            session.close()
            return False

    random.seed(7)
    customers: list[Customer] = []
    today = date.today()

    for idx in range(15):
        first = FIRST_NAMES[idx]
        last = LAST_NAMES[idx % len(LAST_NAMES)]
        customer = Customer(
            customer_id=f"CUST-{1000 + idx}",
            full_name=f"{first} {last}",
            email=f"{first.lower()}.{last.lower()}@test.com",
            phone=f"+1-555-01{idx:02d}",
            membership_level=random.choice(MEMBERSHIPS),
            created_at=datetime.now(UTC) - timedelta(days=idx * 30),
        )
        session.add(customer)
        customers.append(customer)

    session.commit()

    all_orders: list[Order] = []
    for idx, customer in enumerate(customers):
        order_count = 3 if idx < 10 else 4
        for order_offset in range(order_count):
            product_name, product_type = random.choice(PRODUCTS)
            purchase_date = today - timedelta(days=random.randint(5, 120))
            status = random.choice(ORDER_STATUSES)
            delivery_date = purchase_date + timedelta(days=random.randint(2, 8)) if status != "Pending" else None
            order = Order(
                order_id=f"ORD-{idx + 1:02d}{order_offset + 1:02d}-{uuid4().hex[:4].upper()}",
                customer_id=customer.id,
                product_name=product_name,
                product_type=product_type,
                quantity=random.randint(1, 3),
                price=round(random.uniform(18, 299), 2),
                purchase_date=purchase_date,
                delivery_date=delivery_date,
                order_status=status,
                damaged=random.choice([False, False, False, True]),
                refunded=False,
            )
            session.add(order)
            all_orders.append(order)

    session.commit()

    refundable_orders = [order for order in all_orders if order.order_status == "Delivered"]
    for order in refundable_orders[:10]:
        if random.choice([True, False]):
            refund = Refund(
                refund_id=f"REF-{uuid4().hex[:10].upper()}",
                order_id=order.id,
                customer_id=order.customer_id,
                status="APPROVED",
                reason="Historical seeded refund",
                processed_at=datetime.now(UTC) - timedelta(days=random.randint(1, 200)),
            )
            order.refunded = True
            session.add(refund)

    session.commit()
    ensure_demo_approval_case(session)
    session.close()
    return True


def ensure_demo_approval_case(session=None) -> bool:
    owns_session = session is None
    if owns_session:
        session = SessionLocal()

    assert session is not None

    customer = session.scalar(select(Customer).where(Customer.email == DEMO_APPROVAL_EMAIL))
    if customer is None:
        if owns_session:
            session.close()
        return False

    existing = session.scalar(select(Order).where(Order.order_id == DEMO_APPROVAL_ORDER_ID))
    if existing is None:
        demo_order = Order(
            order_id=DEMO_APPROVAL_ORDER_ID,
            customer_id=customer.id,
            product_name="Demo Refundable Headphones",
            product_type="physical",
            quantity=1,
            price=129.99,
            purchase_date=date.today() - timedelta(days=7),
            delivery_date=date.today() - timedelta(days=4),
            order_status="Delivered",
            damaged=False,
            refunded=False,
        )
        session.add(demo_order)
    else:
        existing.customer_id = customer.id
        existing.product_name = "Demo Refundable Headphones"
        existing.product_type = "physical"
        existing.quantity = 1
        existing.price = 129.99
        existing.purchase_date = date.today() - timedelta(days=7)
        existing.delivery_date = date.today() - timedelta(days=4)
        existing.order_status = "Delivered"
        existing.damaged = False
        existing.refunded = False

    session.commit()

    if owns_session:
        session.close()
    return True


def reset_demo_approval_case(session=None) -> bool:
    owns_session = session is None
    if owns_session:
        session = SessionLocal()

    assert session is not None

    order = session.scalar(select(Order).where(Order.order_id == DEMO_APPROVAL_ORDER_ID))
    if order is None:
        ensure_demo_approval_case(session)
        order = session.scalar(select(Order).where(Order.order_id == DEMO_APPROVAL_ORDER_ID))

    if order is None:
        if owns_session:
            session.close()
        return False

    related_refunds = list(session.scalars(select(Refund).where(Refund.order_id == order.id)))
    for refund in related_refunds:
        session.delete(refund)

    order.refunded = False
    order.purchase_date = date.today() - timedelta(days=7)
    order.delivery_date = date.today() - timedelta(days=4)
    order.order_status = "Delivered"
    order.damaged = False

    session.commit()

    if owns_session:
        session.close()
    return True


if __name__ == "__main__":
    seed()
