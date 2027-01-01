from dto.base.base import (
    BasePatchDTO,
    BaseMultipleConditionsDTO,
    BaseFilterDTO,
)


class MatchPairPatchDTO(BasePatchDTO):
    right_answer_id: int


class MatchPairConditionDTO(BaseMultipleConditionsDTO):
    question_id: int
    left_answer_id: int


class MatchPairFilterDTO(BaseFilterDTO):
    question_id: int
