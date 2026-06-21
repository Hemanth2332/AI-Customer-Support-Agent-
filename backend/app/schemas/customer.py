from datetime import datetime

from app.schemas.common import ORMModel


class CustomerRead(ORMModel):
    id: int
    customer_id: str
    full_name: str
    email: str
    phone: str
    membership_level: str
    created_at: datetime
