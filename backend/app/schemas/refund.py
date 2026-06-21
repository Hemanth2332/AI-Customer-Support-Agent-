from pydantic import BaseModel, Field

from app.schemas.common import DecisionPayload


class RefundRequest(BaseModel):
    session_id: str = Field(min_length=3)
    email: str
    order_id: str
    reason: str = Field(min_length=3)


class RefundResponse(BaseModel):
    session_id: str
    result: DecisionPayload
