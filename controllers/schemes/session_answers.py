from pydantic import Field
from controllers.schemes.base.base import (
    BaseSchemeResponse,
    BaseSchemeCreate,
    BaseSchemeCondition,
    BaseSchemeFilter,
)
from typing import List, Literal


class BaseSessionAnswer:
    session_id: int
    question_id: int


class UserChoiceAnswerPassResponse(BaseSchemeResponse):
    kind: Literal["choice"] = "choice"
    selected_answer_ids: List[int]


class UserInputAnswerPassResponse(BaseSchemeResponse):
    kind: Literal["input"] = "input"
    text: str


class UserOrderAnswerPassResponse(BaseSchemeResponse):
    kind: Literal["order"] = "order"
    ordered_answer_ids: List[int]


class MatchPairPass:
    left_answer_id: int
    right_answer_id: int


class UserMatchAnswerPassResponse(BaseSchemeResponse):
    kind: Literal["match"] = "match"
    matched_answer_ids: List[MatchPairPass]


UserAnswerPassResponse = (
    UserChoiceAnswerPassResponse
    | UserInputAnswerPassResponse
    | UserOrderAnswerPassResponse
    | UserMatchAnswerPassResponse
)


class UserChoiceAnswerCreate:
    pass


class UserInputAnswerCreate:
    pass


class UserOrderAnswerCreate:
    pass


class UserMatchAnswerCreate:
    pass


class UserChoiceAnswerEdit:
    pass


class UserInputAnswerEdit:
    pass


class UserOrderAnswerEdit:
    pass


class UserMatchAnswerEdit:
    pass


class UserChoiceAnswerCondition:
    session_id: int
    question_id: int
    answer_id: int


class UserInputAnswerCondition:
    session_id: int
    question_id: int


class UserOrderAnswerCondition:
    session_id: int
    question_id: int
    answer_id: int


class UserMatchAnswerCondition:
    session_id: int
    question_id: int
    left_answer_id: int


class SessionAnswerFilter:
    session_id: int
    question_id: int | None
