from datetime import datetime

from app.schemas.common import ORMModel


class AgentLogRead(ORMModel):
    id: int
    session_id: str
    step: str
    tool_name: str | None
    status: str
    details: str
    timestamp: datetime
