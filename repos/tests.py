from sqlalchemy import ColumnElement, exists, select
from sqlalchemy.ext.asyncio import AsyncSession
from orm.tables import tests_table, topic_test_table, questions_table
from repos.base.base import BaseRepository
from domain.tests import TestDomain
from dto.tests import TestConditionDTO, TestFilterDTO
from enums.test_filter import TopicSearchMode
from typing import List


class TestRepository(BaseRepository[TestDomain, TestConditionDTO, TestFilterDTO]):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session, TestDomain, tests_table)

    async def get_by_question_id(self, question_id: int | None) -> TestDomain | None:
        if question_id is None:
            raise RuntimeError()
        stmnt = (
            select(questions_table, self._table)
            .join(
                self._table, self._table.c.key_name == questions_table.c.test_key_name
            )
            .where(questions_table.c.id == question_id)
            .limit(1)
        )
        return (await self._session.execute(stmnt)).scalar_one_or_none()

    def _get_condition(self, condition: TestConditionDTO) -> ColumnElement[bool]:
        if condition.id is not None:
            return self._table.c.id == condition.id
        elif condition.key_name is not None:
            return self._table.c.key_name == condition.key_name
        else:
            raise ValueError("")

    def _build_filter_conditions(
        self, filters: TestFilterDTO
    ) -> List[ColumnElement[bool]]:
        conditions: list[ColumnElement[bool]] = []
        if filters.topic_ids is not None:
            if filters.topics_search_mode == TopicSearchMode.ONE:
                conditions.append(
                    exists().where(
                        topic_test_table.c.test_id == self._table.c.id,
                        topic_test_table.c.topic_id.in_(filters.topic_ids),
                    )
                )
            else:
                for topic_id in filters.topic_ids:
                    conditions.append(
                        exists().where(
                            topic_test_table.c.test.id == self._table.c.id,
                            topic_test_table.c.topic_id == topic_id,
                        )
                    )
        if filters.created_by is not None:
            conditions.append(self._table.c.created_by == filters.created_by)
        if filters.created_after is not None:
            conditions.append(self._table.c.created_at > filters.created_after)
        if filters.created_before is not None:
            conditions.append(self._table.c.created_at < filters.created_before)
        if filters.title is not None:
            conditions.append(self._table.c.title.ilike(f"%{filters.title}%"))
        if not filters.apply_deleted:
            conditions.append(self._table.c.deleted_at.is_(None))
        return conditions
