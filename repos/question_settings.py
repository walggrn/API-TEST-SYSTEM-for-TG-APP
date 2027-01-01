from sqlalchemy import ColumnElement
from sqlalchemy.ext.asyncio import AsyncSession
from dto.base.page import PageDTO, PageSettingDTO
from orm.tables import question_settings_table
from domain.question_settings import QuestionSettingDomain
from repos.base.base import BaseRepository
from dto.question_settings import (
    QuestionSettingConditionDTO,
    QuestionSettingFilterDTO,
)
from typing import List


class QuestionSettingRepository(
    BaseRepository[
        QuestionSettingDomain,
        QuestionSettingConditionDTO,
        QuestionSettingFilterDTO,
    ]
):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session, QuestionSettingDomain, question_settings_table)

    async def get(
        self, condition: QuestionSettingConditionDTO
    ) -> QuestionSettingDomain | None:
        raise NotImplementedError()

    async def list(
        self,
        filters: QuestionSettingFilterDTO | None = None,
        page_setting: PageSettingDTO | None = None,
    ) -> PageDTO[QuestionSettingDomain]:
        raise NotImplementedError()

    def _get_condition(
        self,
        condition: QuestionSettingConditionDTO,
    ) -> ColumnElement[bool]:
        return self._table.c.question_id == condition.question_id

    def _build_filter_conditions(
        self, filters: QuestionSettingFilterDTO
    ) -> List[ColumnElement[bool]]:
        conditions: list[ColumnElement[bool]] = []
        if filters.point is not None:
            conditions.append(self._table.c.point == filters.point)
        if filters.penalty is not None:
            conditions.append(self._table.c.penalty == filters.penalty)
        if filters.partial_credit is not None:
            conditions.append(self._table.c.partial_credit.is_(filters.partial_credit))
        return conditions
