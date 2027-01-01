from dataclasses import dataclass, replace
from typing import Self
from domain.base.base import BaseDomain
from domain.answers import BaseAnswerDomain
from domain.exceptions.exceptions import RuntimeError, ConflictError
from dto.match_pairs import MatchPairPatchDTO


@dataclass(frozen=True, kw_only=True)
class MatchPairDomain(BaseDomain):
    question_id: int | None = None
    left_answer_id: int
    right_answer_id: int

    def __post_init__(self):
        if self.question_id is not None:
            self._validate_int_field("question_id", self.question_id, 0)
        self._validate_int_field("left_answer_id", self.left_answer_id, 0)
        self._validate_int_field("right_answer_id", self.right_answer_id, 0)
        if self.left_answer_id == self.right_answer_id:
            raise ConflictError("")

    def validate_to_add_model(self) -> None:
        if self.question_id is None:
            raise RuntimeError("")

    def set_edited_fields(self, edited_fields: MatchPairPatchDTO) -> Self:
        return replace(self, **edited_fields.model_dump(exclude_none=True))


@dataclass(frozen=True, kw_only=True)
class MatchPairWithAnswersDomain(BaseDomain):
    question_id: int | None = None
    left_answer: BaseAnswerDomain
    right_answer: BaseAnswerDomain

    def __post_init__(self):
        if self.question_id is not None:
            self._validate_int_field("question_id", self.question_id, 0)
        self.left_answer.validate_to_add_model()
        self.right_answer.validate_to_add_model()
