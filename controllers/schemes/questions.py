from controllers.schemes.base.base import (
    BaseSchemeResponse,
    BaseSchemeCreate,
    BaseSchemeEdit,
    BaseSchemeCondition,
    BaseSchemeFilter,
)
from enums.questions import QuestionType
from controllers.schemes.question_settings import QuestionSettingCreate
from controllers.schemes.answers import (
    AnswerResponse,
    AnswerPassResponse,
    AnswerBatchCreate,
    AnswerMatchPairCreate,
)
from controllers.schemes.session_answers import UserAnswerPassResponse
from typing import List


class QuestionResponse(BaseSchemeResponse):
    id: int
    test_key_name: str
    type: QuestionType
    text: str
    order_in_test: int


class QuestionWithAnswersResponse(BaseSchemeResponse):
    id: int
    test_key_name: str
    type: QuestionType
    text: str
    order_in_test: int
    answers: AnswerResponse


class QuestionPassResponse(BaseSchemeResponse):
    id: int
    type: QuestionType
    text: str
    answers: List[AnswerPassResponse]
    user_answer: UserAnswerPassResponse | None


class QuestionCreate(BaseSchemeCreate):
    test_key_name: str
    type: QuestionType
    text: str
    order_in_test: int
    setting: QuestionSettingCreate
    answers: list[AnswerBatchCreate] | None
    match_pairs: list[AnswerMatchPairCreate] | None


class QuestionEdit(BaseSchemeEdit):
    text: str
    order_in_test: int


class QuestionCondition(BaseSchemeCondition):
    id: int


class QuestionFilter(BaseSchemeFilter):
    test_key_name: str
    type: QuestionType | None = None
