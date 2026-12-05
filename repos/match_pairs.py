from sqlalchemy import ColumnElement
from sqlalchemy.ext.asyncio import AsyncSession
from orm.tables import answer_match_pairs_table
from repos.base.base import BaseRepository
from domain.match_pairs import MatchPairDomain
from dto.match_pairs import MatchPairConditionDTO, MatchPairFilterDTO
from typing import List


class MatchPairRepository(
    BaseRepository[
        MatchPairDomain,
        MatchPairConditionDTO,
        MatchPairFilterDTO,
    ]
):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session, MatchPairDomain, answer_match_pairs_table)

    def _get_condition(
        self, condition: MatchPairConditionDTO
    ) -> List[ColumnElement[bool]]:
        return [
            self._table.c.question_id == condition.question_id,
            self._table.c.left_answer_id == condition.left_answer_id,
        ]

    def _build_filter_conditions(
        self, filters: MatchPairFilterDTO
    ) -> List[ColumnElement[bool]]:
        return [self._table.c.question_id == filters.question_id]
