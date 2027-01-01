from dataclasses import dataclass, replace
from domain.base.base import BaseDomain
from domain.exceptions.exceptions import EmptyFieldError, WrongFieldFormatError
from domain.answers import BaseAnswerDomain
from dto.session_answers import UserInputAnswerPatchDTO, UserOrderAnswerPatchDTO
from typing import List, Self
from dto.base.base import BasePatchDTO


@dataclass(frozen=True, kw_only=True)
class UserChoiceAnswerDomain(BaseDomain):
    session_id: int
    question_id: int
    answer_id: int

    def __post_init__(self):
        self._validate_int_field("session_id", self.session_id, 0)
        self._validate_int_field("question_id", self.question_id, 0)
        self._validate_int_field("answer_id", self.answer_id, 0)

    def set_edited_fields(self, edited_fields: dict) -> Self:
        raise NotImplementedError


@dataclass(frozen=True, kw_only=True)
class UserInputAnswerDomain(BaseDomain):
    session_id: int
    question_id: int
    input_text: str  # макс длина 64

    def __post_init__(self):
        self._validate_int_field("session_id", self.session_id, 0)
        self._validate_int_field("question_id", self.question_id, 0)
        self._validate_string_field("input_text", self.input_text, 0, 64, False)

    def set_edited_fields(self, edited_fields: dict) -> Self:
        return super().set_edited_fields(edited_fields)


@dataclass(frozen=True, kw_only=True)
class UserOrderAnswerDomain(BaseDomain):
    session_id: int
    question_id: int
    order_answer_ids: List[int]

    def __post_init__(self):
        self._validate_int_field("session_id", self.session_id, 0)
        self._validate_int_field("question_id", self.question_id, 0)
        self._validate_int_field("len_order_answer_ids", len(self.order_answer_ids), 1)
        for ans_id in self.order_answer_ids:
            self._validate_int_field(f"order_answer_ids_{ans_id}", ans_id, 0)

    def set_edited_fields(self, edited_fields: dict) -> Self:
        return super().set_edited_fields(edited_fields)


@dataclass(frozen=True, kw_only=True)
class UserMatchAnswerDomain(BaseDomain):
    session_id: int
    question_id: int
    left_answer: BaseAnswerDomain
    right_answer: BaseAnswerDomain

    def __post_init__(self):
        if self.session_id < 0:
            raise WrongFieldFormatError("")
        if self.question_id < 0:
            raise WrongFieldFormatError("")
        if self.left_answer.id == self.right_answer.id:
            raise ValidationError("")
        if self.left_answer.side == self.right_answer.side:
            raise ValidationError("")


UserAnswerDomain = (
    UserChoiceAnswerDomain
    | UserInputAnswerDomain
    | UserOrderAnswerDomain
    | UserMatchAnswerDomain
)
