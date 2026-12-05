from dataclasses import dataclass
from domain.base.base import BaseDomain
from domain.exceptions.exceptions import (
    EmptyFieldError,
    WrongFieldFormatError,
    ValidationError,
)
from domain.answers import AnswerDomain
from typing import List


@dataclass(frozen=True, kw_only=True)
class UserChoiceAnswerDomain(BaseDomain):
    session_id: int
    question_id: int
    answer_id: int

    def __post_init__(self):
        if self.session_id < 0:
            raise WrongFieldFormatError("")
        if self.question_id < 0:
            raise WrongFieldFormatError("")
        if self.answer_id < 0:
            raise WrongFieldFormatError("")


@dataclass(frozen=True, kw_only=True)
class UserInputAnswerDomain(BaseDomain):
    session_id: int
    question_id: int
    input_text: str  # макс длина 64

    def __post_init__(self):
        if self.session_id < 0:
            raise WrongFieldFormatError("")
        if self.question_id < 0:
            raise WrongFieldFormatError("")
        input_text = self.input_text.strip()
        if input_text == "":
            raise EmptyFieldError("")
        if len(input_text) > 64:
            raise WrongFieldFormatError("")


@dataclass(frozen=True, kw_only=True)
class UserOrderAnswerDomain(BaseDomain):
    session_id: int
    question_id: int
    order_answer_ids: List[int]

    def __post_init__(self):
        if self.session_id < 0:
            raise WrongFieldFormatError("")
        if self.question_id < 0:
            raise WrongFieldFormatError("")
        if len(self.order_answer_ids) == 0:
            raise EmptyFieldError("")
        for ans_id in self.order_answer_ids:
            if ans_id < 0:
                raise WrongFieldFormatError("")


@dataclass(frozen=True, kw_only=True)
class UserMatchAnswerDomain(BaseDomain):
    session_id: int
    question_id: int
    left_answer: AnswerDomain
    right_answer: AnswerDomain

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
