from dataclasses import dataclass
from domain.base.base import BaseDomain
from domain.exceptions.exceptions import IDExistsButObjectNotCreated
from enums.answers import AnswerContentType, AnswerMatchSide


@dataclass(frozen=True, kw_only=True)
class BaseAnswerDomain(BaseDomain):
    id: int | None = None
    question_id: int
    content_type: AnswerContentType = AnswerContentType.TEXT
    content: str  # длина до 1024

    def __post_init__(self):
        pass

    def validate_to_create(self):
        if self.id is not None:
            raise IDExistsButObjectNotCreated("")


@dataclass(frozen=True, kw_only=True)
class ChoiceAnswerDomain(BaseAnswerDomain):
    display_order: int  # порядок отображения в вопросе(от 0)
    is_correct: bool | None = (
        None  # флаг вопрос верный(для вопроса с выбором вариантов)
    )

    def __post_init__(self):
        self._validate_int_field("question_id", self.question_id, 0)
        self._validate_string_field("content", self.content, 1, 1024, False)

        self._validate_int_field("display_order", self.display_order, 0)


@dataclass(frozen=True, kw_only=True)
class InputAnswerDomain(BaseAnswerDomain):
    def __post_init__(self):
        self._validate_int_field("question_id", self.question_id, 0)
        self._validate_string_field("content", self.content, 1, 1024)


@dataclass(frozen=True, kw_only=True)
class OrderAnswerDomain(BaseAnswerDomain):
    display_order: int  # порядок отображения в вопросе(от 0)
    correct_order: int  # правильный порядок(для вопроса про порядок)

    def __post_init__(self):
        self._validate_int_field("question_id", self.question_id, 0)
        self._validate_string_field("content", self.content, 1, 1024, False)

        self._validate_int_field("display_order", self.display_order, 0)
        self._validate_int_field("correct_order", self.correct_order, 0)


@dataclass(frozen=True, kw_only=True)
class MatchAnswerDomain(BaseAnswerDomain):
    side: AnswerMatchSide
    display_order: int  # порядок отображения в вопросе(от 0)

    def __post_init__(self):
        self._validate_int_field("question_id", self.question_id, 0)
        self._validate_string_field("content", self.content, 1, 1024, False)

        self._validate_int_field("display_order", self.display_order, 0)
