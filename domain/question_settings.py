from dataclasses import dataclass, replace
from typing import Self
from domain.base.base import BaseDomain
from domain.exceptions.exceptions import (
    EmptyFieldError,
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
        if not (1.0 < self.point < 10.0):
            raise WrongFieldFormatError(
                "Минимальное количество баллов за тест - 1 очко. Максимальное - 10 очков."
            )
        if not (0.0 < self.penalty <= self.point):
            raise WrongFieldFormatError("")
        if not self.partial_credit:
            if self.penalty != self.point:
                raise WrongFieldFormatError("")

    def set_edited_fields(self, edited_fields: QuestionSettingPatchDTO) -> Self:
        return replace(self, **edited_fields.model_dump(exclude_unset=True))

    def validate_to_add_model(self) -> None:
        pass

    def set_question_id(self, question_id: int):
        if question_id < 0:
            raise WrongFieldFormatError()
        return replace(self, question_id=question_id)
