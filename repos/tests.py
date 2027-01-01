from dataclasses import replace
from sqlalchemy import ColumnElement, Select, exists, select
from sqlalchemy.ext.asyncio import AsyncSession
from dto.base.page import PageDTO, PageSettingDTO
from orm.tables import (
    tests_table,
    topic_test_table,
    test_settings_table,
    questions_table,
    question_settings_table,
    answers_table,
    answer_match_pairs_table,
)
from repos.base.base import BaseRepository
from domain.tests import TestDomain
from dto.tests import TestConditionDTO, TestFilterDTO
from enums.test_filter import TopicSearchMode
from collections import defaultdict
from typing import List, Any


class TestRepository(BaseRepository[TestDomain, TestConditionDTO, TestFilterDTO]):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session, TestDomain, tests_table)

    async def get(
        self, condition: TestConditionDTO, for_update: bool = False
    ) -> TestDomain | None:
        stmnt = (
            select(self._table, test_settings_table)
            .join(
                test_settings_table, test_settings_table.c.test_id == self._table.c.id
            )
            .where(self._get_condition(condition))
        )
        if for_update:
            stmnt = self._build_for_update(stmnt)
        res = (await self._session.execute(stmnt)).first()
        if res is None:
            return None
        test, setting = res
        return replace(test, setting=setting)

    async def get_with_questions(
        self, condition: TestConditionDTO, for_update: bool = False
    ) -> TestDomain | None:
        test = await self.get(condition, for_update)
        if test is None:
            return None

        q_stmnt = (
            select(questions_table)
            .where(questions_table.c.test_key_name == test.key_name)
            .order_by(questions_table.c.order_in_test)
        )
        q_rows = (await self._session.execute(q_stmnt)).all()
        if not q_rows:
            return replace(test, questions=())
        q_ids = [q.id for q in q_rows]

        qs_stmnt = select(question_settings_table).where(
            question_settings_table.c.question_id.in_(q_ids)
        )
        qs_rows = (await self._session.execute(qs_stmnt)).all()
        qs_map: dict[int, Any] = {r.question_id: r for r in qs_rows}

        a_stmnt = (
            select(answers_table)
            .where(answers_table.c.question_id.in_(q_ids))
            .order_by(answers_table.c.question_id, answers_table.c.display_order)
        )
        a_rows = (await self._session.execute(a_stmnt)).all()
        answers_by_q: dict[int, list] = defaultdict(list)
        for a in a_rows:
            answers_by_q[a.question_id].append(a)

        # 5. Пары — batch, только для MATCH-вопросов
        match_qids = [r.id for r in q_rows if r.type == QuestionType.MATCH]
        pairs_by_q: dict[int, list] = defaultdict(list)
        if match_qids:
            p_stmt = select(answer_match_pairs_table).where(
                answer_match_pairs_table.c.question_id.in_(match_qids)
            )
            for p in (await self._session.execute(p_stmt)).all():
                pairs_by_q[p.question_id].append(p)

        # 6. Фабрика — подклассы по type
        questions = tuple(
            self._build_question(q_row, qs_map, answers_by_q, pairs_by_q)
            for q_row in q_rows
        )

        return replace(test, questions=questions)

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
        return conditions

    def _build_for_update(self, stmnt: Select) -> Select:
        return stmnt.with_for_update()
