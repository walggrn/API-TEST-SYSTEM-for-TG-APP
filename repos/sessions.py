from sqlalchemy import ColumnElement, select
from sqlalchemy.ext.asyncio import AsyncSession
from orm.tables import sessions_table
from repos.base.base import BaseRepository
from domain.sessions import SessionDomain
from dto.sessions import (
    SessionConditionDTO,
    SessionFilterDTO,
)
from enums.sessions import SessionState
from typing import List


class SessionRepository(
    BaseRepository[SessionDomain, SessionConditionDTO, SessionFilterDTO]
):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session, SessionDomain, sessions_table)

    async def get_active_session_test_by_user(
        self, user_tg_id: int, test_key_name: str
    ) -> SessionDomain | None:
        stmnt = select(self._table)
        stmnt = stmnt.where(
            *self._build_filter_conditions(
                SessionFilterDTO(
                    user_tg_id=user_tg_id,
                    test_key_name=test_key_name,
                    state=SessionState.IN_PROGRESS,
                )
            )
        )
        res = await self._session.execute(stmnt.limit(1))
        return res.scalar_one_or_none()

    def _get_condition(self, condition: SessionConditionDTO) -> ColumnElement[bool]:
        return self._table.c.id == condition.id

    def _build_filter_conditions(
        self, filters: SessionFilterDTO
    ) -> List[ColumnElement[bool]]:
        conditions: list[ColumnElement[bool]] = []
        if filters.user_id is not None:
            conditions.append(self._table.c.user_id == filters.user_id)
        if filters.test_key_name is not None:
            conditions.append(self._table.c.test_id == filters.test_key_name)
        if filters.started_before is not None:
            conditions.append(self._table.c.started_at < filters.started_before)
        if filters.started_after is not None:
            conditions.append(self._table.c.started_at > filters.started_after)
        if filters.state is not None:
            conditions.append(self._table.c.state == filters.state)
        return conditions
