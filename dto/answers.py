from dto.base.base import (
    BasePatchDTO,
    BaseOneConditionDTO,
    BaseMultipleConditionsDTO,
    BaseFilterDTO,
)
from enums.answers import AnswerContentType, AnswerMatchSide


class AnswerPatchDTO(BasePatchDTO):
    content: str | None = None
    side: AnswerMatchSide | None = None
    display_order: int | None = None
    correct_order: int | None = None
    is_correct: int | None = None


class AnswerConditionDTO(BaseOneConditionDTO):
    id: int


class AnswerFilterDTO(BaseFilterDTO):
    question_id: int | None = None
    content_type: AnswerContentType | None = None
    side: AnswerMatchSide | None = None
    display_order: int | None = None
    correct_order: int | None = None
    is_correct: bool | None = None
