from sqlalchemy import ColumnElement
from sqlalchemy.ext.asyncio import AsyncSession
from dto.base.page import PageDTO, PageSettingDTO
from orm.tables import test_settings_table
from repos.base.base import BaseRepository
from domain.test_settings import TestSettingDomain
from dto.test_settings import (
    TestSettingConditionDTO,
    TestSettingFilterDTO,
)
from typing import List


class TestSettingRepository(
    BaseRepository[TestSettingDomain, TestSettingConditionDTO, TestSettingFilterDTO]
):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session, TestSettingDomain, test_settings_table)

    async def get(self, condition: TestSettingConditionDTO) -> TestSettingDomain | None:
        raise NotImplementedError()

    async def list(
        self,
        filters: TestSettingFilterDTO | None = None,
        page_setting: PageSettingDTO | None = None,
    ) -> PageDTO[TestSettingDomain]:
        raise NotImplementedError()

    def _get_condition(self, condition: TestSettingConditionDTO) -> ColumnElement[bool]:
        return self._table.c.test_id == condition.test_id

    def _build_filter_conditions(
        self, filters: TestSettingFilterDTO
    ) -> List[ColumnElement[bool]]:
        conditions: list[ColumnElement[bool]] = []
        if filters.is_private is not None:
            conditions.append(self._table.c.is_public.is_(filters.is_private))
        if filters.can_review is not None:
            conditions.append(self._table.c.can_review.is_(filters.can_review))
        if filters.limit_attempts is not None:
            conditions.append(self._table.c.limit_attempts == filters.limit_attempts)
        if filters.test_time_pass_less is not None:
            conditions.append(
                self._table.c.test_pass_time < filters.test_time_pass_less
            )
        if filters.test_time_pass_more is not None:
            conditions.append(
                self._table.c.test_pass_time > filters.test_time_pass_more
            )
        return conditions
