from dto.base.base import (
    BaseMultipleConditionsDTO,
    BaseFilterDTO,
)


class SessionAnswerConditionDTO(BaseMultipleConditionsDTO): ...


class UserChoiceAnswerConditionDTO(SessionAnswerConditionDTO):
    session_id: int
    question_id: int
    answer_id: int


class UserInputAnswerConditionDTO(SessionAnswerConditionDTO):
    session_id: int
    question_id: int


class UserOrderAnswerConditionDTO(SessionAnswerConditionDTO):
    session_id: int
    question_id: int


class UserMatchAnswerConditionDTO(SessionAnswerConditionDTO):
    session_id: int
    question_id: int
    left_answer_id: int


class SessionAnswerFilterDTO(BaseFilterDTO):
    session_id: int
    question_id: int | None
