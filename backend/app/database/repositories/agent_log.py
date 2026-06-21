from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.models import AgentLog


class AgentLogRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def create(self, log: AgentLog) -> AgentLog:
        self.session.add(log)
        self.session.commit()
        self.session.refresh(log)
        return log

    def update(self, log: AgentLog) -> AgentLog:
        self.session.add(log)
        self.session.commit()
        self.session.refresh(log)
        return log

    def list_recent(self, limit: int = 100, session_id: str | None = None) -> list[AgentLog]:
        stmt = select(AgentLog)
        if session_id:
            stmt = stmt.where(AgentLog.session_id == session_id)
        stmt = stmt.order_by(AgentLog.timestamp.desc()).limit(limit)
        return list(self.session.scalars(stmt))

    def delete_all(self) -> int:
        logs = list(self.session.scalars(select(AgentLog)))
        count = len(logs)
        for log in logs:
            self.session.delete(log)
        self.session.commit()
        return count
