from fastapi import Depends
from sqlalchemy.orm import Session

from app.agent.workflow import RefundAgentWorkflow
from app.database.session import get_db_session
from app.services.conversation_service import ConversationService
from app.services.customer_service import CustomerService
from app.services.logging_service import LoggingService
from app.services.order_service import OrderService


def get_session(session: Session = Depends(get_db_session)) -> Session:
    return session


def get_customer_service(session: Session = Depends(get_session)) -> CustomerService:
    return CustomerService(session)


def get_order_service(session: Session = Depends(get_session)) -> OrderService:
    return OrderService(session)


def get_conversation_service(session: Session = Depends(get_session)) -> ConversationService:
    return ConversationService(session)


def get_logging_service(session: Session = Depends(get_session)) -> LoggingService:
    return LoggingService(session)


def get_workflow(session: Session = Depends(get_session)) -> RefundAgentWorkflow:
    return RefundAgentWorkflow(session)
