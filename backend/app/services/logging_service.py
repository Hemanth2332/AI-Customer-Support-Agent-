from __future__ import annotations

import json
from datetime import datetime
from typing import Any

from sqlalchemy.orm import Session

from app.database.models import AgentLog
from app.database.repositories.agent_log import AgentLogRepository
from app.services.websocket import ws_manager


class LoggingService:
    def __init__(self, session: Session) -> None:
        self.repository = AgentLogRepository(session)

    async def _broadcast(self, record: AgentLog) -> None:
        await ws_manager.broadcast(
            "logs",
            {
                "id": record.id,
                "session_id": record.session_id,
                "step": record.step,
                "tool_name": record.tool_name,
                "status": record.status,
                "details": record.details,
                "timestamp": record.timestamp.isoformat(),
            },
        )

    async def log(
        self,
        *,
        session_id: str,
        step: str,
        status: str,
        details: dict[str, Any] | str,
        tool_name: str | None = None,
    ) -> AgentLog:
        rendered_details = details if isinstance(details, str) else json.dumps(details, default=str)
        record = self.repository.create(
            AgentLog(
                session_id=session_id,
                step=step,
                tool_name=tool_name,
                status=status,
                details=rendered_details,
            )
        )
        await self._broadcast(record)
        return record

    async def update_log(
        self,
        record: AgentLog,
        *,
        status: str,
        details: dict[str, Any] | str,
        tool_name: str | None = None,
    ) -> AgentLog:
        record.status = status
        record.details = details if isinstance(details, str) else json.dumps(details, default=str)
        if tool_name is not None:
            record.tool_name = tool_name
        updated = self.repository.update(record)
        await self._broadcast(updated)
        return updated

    async def log_and_update(
        self,
        *,
        session_id: str,
        step: str,
        in_progress_details: dict[str, Any] | str,
        final_status: str,
        final_details: dict[str, Any] | str,
        tool_name: str | None = None,
    ) -> AgentLog:
        record = await self.log(
            session_id=session_id,
            step=step,
            status="IN_PROGRESS",
            details=in_progress_details,
            tool_name=tool_name,
        )
        return await self.update_log(
            record,
            status=final_status,
            details=final_details,
            tool_name=tool_name,
        )

    def list_recent(self, limit: int = 100, session_id: str | None = None) -> list[AgentLog]:
        return self.repository.list_recent(limit=limit, session_id=session_id)

    def clear_all(self) -> int:
        return self.repository.delete_all()
