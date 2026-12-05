from sqlalchemy import ColumnElement, select
from sqlalchemy.ext.asyncio import AsyncSession
from orm.tables import questions_table
from domain.questions import QuestionDomain
from repos.base.base import BaseRepository
from dto.questions import QuestionConditionDTO, QuestionFilterDTO
from typing import List


class QuestionRepository(
    BaseRepository[QuestionDomain, QuestionConditionDTO, QuestionFilterDTO]
):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session, QuestionDomain, questions_table)

    async def get_first_question_id_by_test_id(self, test_key_name: str) -> int | None:
        """получаем первый вопрос по порядку теста"""
        stmnt = (
            select(self._table.c.id)
            .where(
                self._table.c.test_key_name == test_key_name,
                self._table.c.deleted_at.is_(None),
            )
            .order_by(self._table.c.order_in_test)
            .limit(1)
        )
        return (await self._session.execute(stmnt)).scalar_one_or_none()

    async def get_next_question_id_in_test(
        self, test_key_name: str, current_question_id: int, is_next: bool = True
    ) -> int | None:
        """получаем следующий(предыдущий) вопрос по порядку за текущим вопросом"""
        stmnt = select(self._table.c.id)
        if is_next:
            stmnt = (
                stmnt.where(
                    self._table.c.test_key_name == test_key_name,
                    self._table.c.id > current_question_id,
                )
                .order_by(self._table.c.order_in_test)
                .limit(1)
            )
        else:
            stmnt = (
                stmnt.where(
                    self._table.c.test_key_name == test_key_name,
                    self._table.c.id < current_question_id,
                )
                .order_by(self._table.c.order_in_test.desc())
                .limit(1)
            )
        return (await self._session.execute(stmnt)).scalar_one_or_none()

    def _get_condition(self, condition: QuestionConditionDTO) -> ColumnElement[bool]:
        return self._table.c.id == condition.id

    def _build_filter_conditions(
        self, filters: QuestionFilterDTO
    ) -> List[ColumnElement[bool]]:
        conditions: list[ColumnElement[bool]] = []
        if filters.test_key_name is not None:
            conditions.append(self._table.c.test_id == filters.test_key_name)
        if not filters.apply_deleted:
            conditions.append(self._table.c.deleted_at.is_(None))
        return conditions
