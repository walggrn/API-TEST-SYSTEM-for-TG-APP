from dataclasses import dataclass
from domain.base.base import BaseDomain
from domain.answers import AnswerDomain
from domain.exceptions.exceptions import EmptyFieldError, WrongFieldFormatError


@dataclass(frozen=True, kw_only=True)
class MatchPairDomain(BaseDomain):
    question_id: int | None = None
    left_answer_id: int
    right_answer_id: int

    def __post_init__(self):
        pass


@dataclass(frozen=True, kw_only=True)
class MatchPairWithAnswersDomain(BaseDomain):
    question_id: int | None = None
    left_answer: AnswerDomain
    right_answer: AnswerDomain

    def __post_init__(self):
        pass
