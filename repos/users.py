from sqlalchemy import ColumnElement
from sqlalchemy.ext.asyncio import AsyncSession
from orm.tables import users_table
from repos.base.base import BaseRepository
from domain.users import UserDomain
from dto.users import UserConditionDTO, UserFilterDTO
from typing import List


class UserRepository(BaseRepository[UserDomain, UserConditionDTO, UserFilterDTO]):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session, UserDomain, users_table)

    def _get_condition(self, condition: UserConditionDTO) -> ColumnElement[bool]:
        if condition.id is not None:
            return self._table.c.id == condition.id
        elif condition.tg_id is not None:
            return self._table.c.tg_id == condition.tg_id
        raise ValueError("")

    def _build_filter_conditions(
        self, filters: UserFilterDTO
    ) -> List[ColumnElement[bool]]:
        conditions: list[ColumnElement[bool]] = []
        if filters.tg_username is not None:
            conditions.append(
                self._table.c.tg_username.ilike(f"%{filters.tg_username}%")
            )
        if filters.tg_first_name is not None:
            conditions.append(
                self._table.c.tg_first_name.ilike(f"%{filters.tg_first_name}%")
            )
        if filters.tg_last_name is not None:
            conditions.append(
                self._table.c.tg_last_name.ilike(f"%{filters.tg_last_name}%")
            )
        if filters.role is not None:
            conditions.append(self._table.c.role == filters.role)
        if filters.created_after is not None:
            conditions.append(self._table.c.created_at > filters.created_after)
        if filters.created_before is not None:
            conditions.append(self._table.c.created_at < filters.created_before)
        if filters.is_blocked is not None:
            conditions.append(self._table.c.is_blocked.is_(filters.is_blocked))
        return conditions
