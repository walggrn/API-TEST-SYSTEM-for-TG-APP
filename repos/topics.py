from sqlalchemy import ColumnElement, select
from sqlalchemy.ext.asyncio import AsyncSession
from orm.tables import topics_table, topic_test_table
from domain.topics import TopicDomain
from repos.base.base import BaseRepository
from dto.topics import TopicConditionDTO, TopicFilterDTO
from collections import defaultdict
from typing import List


class TopicRepository(BaseRepository[TopicDomain, TopicConditionDTO, TopicFilterDTO]):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session, TopicDomain, topics_table)

    async def list_by_tests(self, test_ids: List[int]) -> dict[int, tuple[TopicDomain, ...]]:
        if len(test_ids) == 0:
            return {}

        stmnt = (
            select(
                topic_test_table.c.test_id,
                topics_table.c.id,
                topics_table.c.name,
            )
            .join(topics_table, topics_table.c.id == topic_test_table.c.topic_id)
            .where(topic_test_table.c.test_id.in_(test_ids))
            .order_by(topic_test_table.c.test_id, topics_table.c.name)
        )
        rows = (await self._session.execute(stmnt)).all()

        grouped: dict[int, list[TopicDomain]] = defaultdict(list)
        for test_id, topic_id, topic_name in rows:
            grouped[test_id].append(
                TopicDomain(id=topic_id, name=topic_name)
            )
        return {test_id: tuple(topics) for test_id, topics in grouped.items()}

    def _get_condition(self, condition: TopicConditionDTO) -> ColumnElement[bool]:
        return self._table.c.id == condition.id

    def _build_filter_conditions(
        self, filters: TopicFilterDTO
    ) -> List[ColumnElement[bool]]:
        conditions: list[ColumnElement[bool]] = []
        if filters.name is not None:
            conditions.append(self._table.c.name.ilike(f"%{filters.name}%"))
        return conditions
