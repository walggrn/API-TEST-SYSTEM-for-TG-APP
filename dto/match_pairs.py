from dto.base.base import (
    BaseMultipleConditionsDTO,
    BaseFilterDTO,
)


class MatchPairConditionDTO(BaseMultipleConditionsDTO):
    question_id: int
    left_answer_id: int


class MatchPairFilterDTO(BaseFilterDTO):
    question_id: int
