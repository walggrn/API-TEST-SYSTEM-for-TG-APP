from dto.base.base import BasePatchDTO, BaseOneConditionDTO, BaseFilterDTO
from enums.questions import QuestionType


class QuestionPatchDTO(BasePatchDTO):
    text: str


class QuestionConditionDTO(BaseOneConditionDTO):
    id: int


class QuestionFilterDTO(BaseFilterDTO):
    test_key_name: str | None = None
    type: QuestionType | None = None
