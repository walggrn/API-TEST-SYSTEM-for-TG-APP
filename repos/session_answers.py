from sqlalchemy import ColumnElement, Table
from sqlalchemy.ext.asyncio import AsyncSession
from orm.tables import (
    user_choices_table,
    user_inputs_table,
    user_orders_table,
    user_matches_table,
)
from repos.base.base import BaseRepository
from domain.session_answers import (
    UserAnswerDomain,
    UserChoiceAnswerDomain,
    UserInputAnswerDomain,
    UserOrderAnswerDomain,
    UserMatchAnswerDomain,
)
from dto.session_answers import (
    SessionAnswerConditionDTO,
    SessionAnswerFilterDTO,
    UserChoiceAnswerConditionDTO,
    UserInputAnswerConditionDTO,
    UserOrderAnswerConditionDTO,
    UserMatchAnswerConditionDTO,
)
from typing import List


class SessionAnswerRepository[
    Domain: UserAnswerDomain,
    ConditionDTO: SessionAnswerConditionDTO,
    FilterDTO: SessionAnswerFilterDTO,
](BaseRepository[Domain, ConditionDTO, FilterDTO]):
    def __init__(self, db_session: AsyncSession, domain: type[Domain], table: Table):
        super().__init__(db_session, domain, table)

    def _get_condition(self, condition: ConditionDTO) -> List[ColumnElement[bool]]:
        raise NotImplementedError

    def _build_filter_conditions(self, filters: FilterDTO) -> List[ColumnElement[bool]]:
        conditions: list[ColumnElement[bool]] = []
        if filters.session_id is not None:
            conditions.append(self._table.c.session_id == filters.session_id)
        if filters.question_id is not None:
            conditions.append(self._table.c.question_id == filters.question_id)
        return conditions


class UserChoiceAnswerRepository(
    SessionAnswerRepository[
        UserChoiceAnswerDomain,
        UserChoiceAnswerConditionDTO,
        SessionAnswerFilterDTO,
    ]
):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session, UserChoiceAnswerDomain, user_choices_table)

    def _get_condition(
        self, condition: UserChoiceAnswerConditionDTO
    ) -> List[ColumnElement[bool]]:
        return [
            self._table.c.session_id == condition.session_id,
            self._table.c.question_id == condition.session_id,
            self._table.c.answer_id == condition.answer_id,
        ]


class UserInputAnswerRepository(
    SessionAnswerRepository[
        UserInputAnswerDomain,
        UserInputAnswerConditionDTO,
        SessionAnswerFilterDTO,
    ]
):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session, UserInputAnswerDomain, user_inputs_table)

    def _get_condition(
        self, condition: UserInputAnswerConditionDTO
    ) -> List[ColumnElement[bool]]:
        return [
            self._table.c.session_id == condition.session_id,
            self._table.c.question_id == condition.question_id,
        ]


class UserOrderAnswerRepository(
    SessionAnswerRepository[
        UserOrderAnswerDomain,
        UserOrderAnswerConditionDTO,
        SessionAnswerFilterDTO,
    ]
):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session, UserOrderAnswerDomain, user_orders_table)

    def _get_condition(
        self, condition: UserOrderAnswerConditionDTO
    ) -> List[ColumnElement[bool]]:
        return [
            self._table.c.session_id == condition.session_id,
            self._table.c.question_id == condition.session_id,
        ]


class UserMatchAnswerRepository(
    SessionAnswerRepository[
        UserMatchAnswerDomain,
        UserMatchAnswerConditionDTO,
        SessionAnswerFilterDTO,
    ]
):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session, UserMatchAnswerDomain, user_matches_table)

    def _get_condition(
        self, condition: UserMatchAnswerConditionDTO
    ) -> List[ColumnElement[bool]]:
        return [
            self._table.c.session_id == condition.session_id,
            self._table.c.question_id == condition.session_id,
            self._table.c.left_answer_id == condition.left_answer_id,
        ]
