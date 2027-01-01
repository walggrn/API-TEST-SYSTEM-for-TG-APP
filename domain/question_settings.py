from dataclasses import dataclass, replace
from typing import Self
from domain.base.base import BaseDomain
from domain.exceptions.exceptions import (
    RuntimeError,
    WrongFieldFormatError,
)
from dto.question_settings import QuestionSettingPatchDTO


@dataclass(frozen=True, kw_only=True)
class QuestionSettingDomain(BaseDomain):
    question_id: int | None
    point: float = 1.0
    penalty: float
    partial_credit: bool = False

    def __post_init__(self):
        self._validate_float_field("point", self.point, 1.0, 10.0)
        self._validate_float_field("penalty", self.penalty, 0.0, self.point)
        if not self.partial_credit:
            if self.penalty != self.point:
                raise WrongFieldFormatError("")

    def validate_to_add_model(self) -> None:
        if self.question_id is None:
            raise RuntimeError("")

    def set_edited_fields(self, edited_fields: QuestionSettingPatchDTO) -> Self:
        return replace(self, **edited_fields.model_dump(exclude_unset=True))

    def set_question_id(self, question_id: int):
        if question_id < 0:
            raise WrongFieldFormatError()
        return replace(self, question_id=question_id)
