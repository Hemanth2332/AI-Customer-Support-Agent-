from datetime import date, datetime

from pydantic import BaseModel, ConfigDict


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class HealthResponse(BaseModel):
    status: str
    timestamp: datetime
    gemini_enabled: bool = False
    model_name: str | None = None
    gemini_api_key_present: bool = False


class DecisionPayload(BaseModel):
    status: str
    reason: str
    policy_rules: list[str]
    refund_id: str | None = None
    order_id: str | None = None
    customer_email: str | None = None


class ValidationResult(BaseModel):
    approved: bool
    status: str
    reason: str
    violated_rules: list[str] = []
    satisfied_rules: list[str] = []
    refund_id: str | None = None


class ErrorResponse(BaseModel):
    detail: str
