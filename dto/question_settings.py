from dto.base.base import BasePatchDTO, BaseOneConditionDTO, BaseFilterDTO


class QuestionSettingPatchDTO(BasePatchDTO):
    point: float | None = None
    penalty: float | None = None
    partial_credit: bool | None = None


class QuestionSettingConditionDTO(BaseOneConditionDTO):
    question_id: int


class QuestionSettingFilterDTO(BaseFilterDTO):
    point: int | None = None
    penalty: float | None = None
    partial_credit: bool | None = None
