from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.models import Conversation


class ConversationRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def create(self, conversation: Conversation) -> Conversation:
        self.session.add(conversation)
        self.session.commit()
        self.session.refresh(conversation)
        return conversation

    def list_by_session(self, session_id: str) -> list[Conversation]:
        stmt = (
            select(Conversation)
            .where(Conversation.session_id == session_id)
            .order_by(Conversation.timestamp.asc())
        )
        return list(self.session.scalars(stmt))

    def delete_all(self) -> int:
        messages = list(self.session.scalars(select(Conversation)))
        count = len(messages)
        for message in messages:
            self.session.delete(message)
        self.session.commit()
        return count
