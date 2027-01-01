from sqlalchemy import ColumnElement, select
from sqlalchemy.ext.asyncio import AsyncSession
from orm.tables import (
    questions_table,
    question_settings_table,
    answers_table,
    answer_match_pairs_table,
)
from domain.questions import ChoiceQuestionDomain, InputQuestionDomain, OrderQuestionDomain, MatchQuestionDomain
from domain.question_settings import QuestionSettingDomain
from domain.answers import BaseAnswerDomain
from domain.match_pairs import MatchPairDomain
from repos.base.base import BaseRepository
from dto.questions import QuestionListItemDTO, QuestionConditionDTO, QuestionFilterDTO
from typing import List


class QuestionRepository(
    BaseRepository[BaseQuestionDomain, QuestionConditionDTO, QuestionFilterDTO]
):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session, BaseQuestionDomain, questions_table)

    async def get(self, condition: QuestionConditionDTO) -> BaseQuestionDomain | None:
        question = self._get_domain(condition)
        if question is None:
            return None
        question_setting = self._session(select(question_settings_table).where(question_settings_table.))

    async def list_by_test(self, filters: QuestionFilterDTO) -> PageDTO[]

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
