from datetime import datetime

from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session

from app.api.dependencies import (
    get_conversation_service,
    get_customer_service,
    get_logging_service,
    get_order_service,
    get_session,
    get_workflow,
)
from app.schemas.chat import ChatMessage, ChatRequest, ChatResponse
from app.schemas.common import DecisionPayload, HealthResponse
from app.schemas.customer import CustomerRead
from app.schemas.log import AgentLogRead
from app.schemas.order import OrderRead
from app.schemas.refund import RefundRequest, RefundResponse
from app.services.conversation_service import ConversationService
from app.services.customer_service import CustomerService
from app.services.gemini_service import GeminiService
from app.services.logging_service import LoggingService
from app.services.order_service import OrderService
from app.services.websocket import ws_manager
from app.database.seed import reset_demo_approval_case

router = APIRouter()
workflow_sessions: dict[str, dict] = {}


def snapshot_state(state: dict) -> dict:
    return {
        "email": state.get("email"),
        "order_id": state.get("order_id"),
        "customer": state.get("customer"),
        "orders": state.get("orders", []),
        "order": state.get("order"),
        "policy": state.get("policy"),
        "validation": state.get("validation"),
        "decision": state.get("decision"),
        "intent": state.get("intent"),
    }


@router.get("/health", response_model=HealthResponse)
def healthcheck() -> HealthResponse:
    gemini = GeminiService()
    return HealthResponse(
        status="ok",
        timestamp=datetime.utcnow(),
        gemini_enabled=gemini.enabled,
        model_name=gemini.settings.model_name if gemini.enabled else None,
        gemini_api_key_present=bool(gemini.settings.gemini_api_key),
    )


@router.get("/customers", response_model=list[CustomerRead])
def list_customers(customer_service: CustomerService = Depends(get_customer_service)) -> list[CustomerRead]:
    return [CustomerRead.model_validate(customer) for customer in customer_service.list_customers()]


@router.get("/orders", response_model=list[OrderRead])
def list_orders(order_service: OrderService = Depends(get_order_service)) -> list[OrderRead]:
    return [OrderRead.model_validate(order) for order in order_service.list_orders()]


@router.get("/logs", response_model=list[AgentLogRead])
def list_logs(
    session_id: str | None = None,
    logging_service: LoggingService = Depends(get_logging_service),
) -> list[AgentLogRead]:
    return [AgentLogRead.model_validate(log) for log in logging_service.list_recent(session_id=session_id)]


@router.delete("/demo/reset")
def reset_demo_state(
    logging_service: LoggingService = Depends(get_logging_service),
    conversation_service: ConversationService = Depends(get_conversation_service),
) -> dict[str, int | str]:
    cleared_logs = logging_service.clear_all()
    cleared_conversations = conversation_service.clear_all()
    workflow_sessions.clear()
    reset_demo_approval_case()
    return {
        "status": "ok",
        "cleared_logs": cleared_logs,
        "cleared_conversations": cleared_conversations,
        "cleared_sessions": 1,
    }


@router.post("/chat", response_model=ChatResponse)
async def chat(
    payload: ChatRequest,
    workflow=Depends(get_workflow),
    conversation_service: ConversationService = Depends(get_conversation_service),
) -> ChatResponse:
    conversation_service.add_message(
        session_id=payload.session_id,
        role="user",
        message=payload.message,
    )
    state = await workflow.run(
        session_id=payload.session_id,
        message=payload.message,
        prior_state=workflow_sessions.get(payload.session_id),
    )
    workflow_sessions[payload.session_id] = snapshot_state(state)
    conversation_service.add_message(
        session_id=payload.session_id,
        role="assistant",
        message=state["response_text"] or "",
        customer_id=state.get("customer", {}).get("id") if state.get("customer") else None,
    )
    messages = [
        ChatMessage(role=item.role, message=item.message, timestamp=item.timestamp)
        for item in conversation_service.list_messages(payload.session_id)
    ]
    decision = DecisionPayload(**state["decision"]) if state.get("decision") else None
    return ChatResponse(
        session_id=payload.session_id,
        reply=state["response_text"] or "",
        decision=decision,
        current_step=state.get("current_step", "respond"),
        messages=messages,
    )


@router.post("/refund", response_model=RefundResponse)
async def refund(
    payload: RefundRequest,
    workflow=Depends(get_workflow),
    conversation_service: ConversationService = Depends(get_conversation_service),
) -> RefundResponse:
    composed_message = (
        f"I'd like a refund. My email is {payload.email}. "
        f"The order ID is {payload.order_id}. Reason: {payload.reason}"
    )
    conversation_service.add_message(
        session_id=payload.session_id,
        role="user",
        message=composed_message,
    )
    state = await workflow.run(payload.session_id, composed_message, workflow_sessions.get(payload.session_id))
    workflow_sessions[payload.session_id] = snapshot_state(state)
    conversation_service.add_message(
        session_id=payload.session_id,
        role="assistant",
        message=state["response_text"] or "",
        customer_id=state.get("customer", {}).get("id") if state.get("customer") else None,
    )
    return RefundResponse(
        session_id=payload.session_id,
        result=DecisionPayload(**(state.get("decision") or {"status": "PENDING", "reason": state["response_text"], "policy_rules": []})),
    )


@router.websocket("/ws/logs")
async def logs_socket(websocket: WebSocket, session: Session = Depends(get_session)) -> None:
    await ws_manager.connect("logs", websocket)
    logger = LoggingService(session)
    try:
        for log in reversed(logger.list_recent(limit=50)):
            await websocket.send_json(AgentLogRead.model_validate(log).model_dump(mode="json"))
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        await ws_manager.disconnect("logs", websocket)
