from __future__ import annotations

from typing import Any, Literal, TypedDict


class AgentState(TypedDict, total=False):
    session_id: str
    user_message: str
    intent: str
    pending_action: Literal[
        "ask_email",
        "lookup_customer",
        "ask_order",
        "lookup_order",
        "load_policy",
        "validate_refund",
        "issue_refund",
        "respond",
    ]
    email: str | None
    order_id: str | None
    customer: dict[str, Any] | None
    orders: list[dict[str, Any]]
    order: dict[str, Any] | None
    policy: str | None
    validation: dict[str, Any] | None
    decision: dict[str, Any] | None
    response_text: str | None
    current_step: str
