from sqlalchemy import ColumnElement
from sqlalchemy.ext.asyncio import AsyncSession
from orm.tables import answers_table
from repos.base.base import BaseRepository
from domain.answers import BaseAnswerDomain
from dto.answers import (
    AnswerConditionDTO,
    AnswerFilterDTO,
)
from typing import List


class AnswerRepository(
    BaseRepository[BaseAnswerDomain, AnswerConditionDTO, AnswerFilterDTO]
):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session, BaseAnswerDomain, answers_table)

    def _get_condition(self, condition: AnswerConditionDTO) -> ColumnElement[bool]:
        if condition.id is not None:
            return self._table.c.id == condition.id

    def _build_filter_conditions(
        self, filters: AnswerFilterDTO
    ) -> List[ColumnElement[bool]]:
        conditions: list[ColumnElement[bool]] = []
        if filters.question_id is not None:
            conditions.append(self._table.c.question_id == filters.question_id)
        if filters.is_correct is not None:
            conditions.append(self._table.c.is_correct.is_(filters.is_correct))
        return conditions
