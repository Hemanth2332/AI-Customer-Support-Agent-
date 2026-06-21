from sqlalchemy.orm import Session

from app.database.models import Conversation
from app.database.repositories.conversation import ConversationRepository


class ConversationService:
    def __init__(self, session: Session) -> None:
        self.repository = ConversationRepository(session)

    def add_message(
        self,
        *,
        session_id: str,
        role: str,
        message: str,
        customer_id: int | None = None,
    ) -> Conversation:
        return self.repository.create(
            Conversation(
                session_id=session_id,
                role=role,
                message=message,
                customer_id=customer_id,
            )
        )

    def list_messages(self, session_id: str) -> list[Conversation]:
        return self.repository.list_by_session(session_id)

    def clear_all(self) -> int:
        return self.repository.delete_all()
