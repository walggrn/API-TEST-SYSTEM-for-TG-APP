from dto.base.base import (
    BaseListItemDTO,
    BasePatchDTO,
    BaseOneConditionDTO,
    BaseFilterDTO,
)
from enums.questions import QuestionType


class QuestionListItemDTO(BaseListItemDTO):
    id: int
    type: QuestionType
    order_in_test: int | None
    text: str

    ready_to_publish: bool
    count_answers: int


class QuestionPatchDTO(BasePatchDTO):
    order_in_test: int | None = None
    text: str | None = None


class QuestionConditionDTO(BaseOneConditionDTO):
    id: int


class QuestionFilterDTO(BaseFilterDTO):
    test_key_name: str | None = None
    type: QuestionType | None = None
