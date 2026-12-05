from pydantic import Field
from controllers.schemes.base.base import (
    BaseSchemeResponse,
    BaseSchemeCreate,
    BaseSchemeEdit,
    BaseSchemeCondition,
    BaseSchemeFilter,
)
from enums.answers import AnswerContentType, AnswerMatchSide


class AnswerResponse(BaseSchemeResponse):
    id: int = Field(description="ID ответа")
    question_id: int = Field(description="ID вопроса")
    content_type: AnswerContentType = Field(
        description="тип контента: текст(по умолчанию), аудио, изображение"
    )
    side: AnswerMatchSide | None = Field(
        default=None,
        description="сторона: левая/правая. для вопросов с сопоставлениями пар",
    )
    content: str = Field(description="строка/url")
    display_order: int | None = Field(
        description="порядок отображения ответа в вопросе"
    )
    correct_order: int | None = Field(
        description="правильный порядок. для вопросов с определением правильного порядка."
    )
    is_correct: bool | None = Field(
        description="флаг верного вопроса. для вопросов с выбором вариантов ответа"
    )


class AnswerPassResponse(BaseSchemeResponse):
    id: int = Field(description="ID ответа")
    content_type: AnswerContentType = Field(
        description="тип контента: текст(по умолчанию), аудио, изображение"
    )
    side: AnswerMatchSide | None = Field(
        default=None,
        description="сторона: левая/правая. для вопросов с сопоставлениями пар",
    )
    content: str = Field(description="строка/url")
    display_order: int = Field(description="порядок отображения ответа в вопросе")


class AnswerCreate(BaseSchemeCreate):
    question_id: int = Field(description="ID вопроса")
    side: AnswerMatchSide | None = Field(
        default=None,
        description="сторона: левая/правая. для вопросов с сопоставлениями пар",
    )
    content_type: AnswerContentType = Field(
        default=AnswerContentType.TEXT,
        description="тип контента: текст(по умолчанию), аудио, изображение",
    )
    content: str = Field(description="строка/url")
    display_order: int | None = Field(
        description="порядок отображения ответа в вопросе"
    )
    correct_order: int | None = Field(
        description="правильный порядок. для вопросов с определением правильного порядка."
    )
    is_correct: bool | None = Field(
        description="флаг верного вопроса. для вопросов с выбором вариантов ответа"
    )


class AnswerBatchCreate(BaseSchemeCreate):
    content_type: AnswerContentType = Field(
        default=AnswerContentType.TEXT,
        description="тип контента: текст(по умолчанию), аудио, изображение",
    )
    content: str = Field(description="строка/url")
    display_order: int | None = Field(
        description="порядок отображения ответа в вопросе"
    )
    correct_order: int | None = Field(
        description="правильный порядок. для вопросов с определением правильного порядка."
    )
    is_correct: bool | None = Field(
        description="флаг верного вопроса. для вопросов с выбором вариантов ответа"
    )


class AnswerMatchPairCreate(BaseSchemeCreate):
    left_answer: AnswerCreate = Field(description="левый ответ в паре")
    right_answer: AnswerCreate = Field(description="правый ответ в паре")


class AnswerMatchPairBatchCreate(BaseSchemeCreate):
    left_answer: AnswerBatchCreate = Field(description="левый ответ в паре")
    right_answer: AnswerBatchCreate = Field(description="правый ответ в паре")


class AnswerEdit(BaseSchemeEdit):
    content: str | None = Field(description="строка/url")
    display_order: int | None = Field(
        description="порядок отображения ответа в вопросе"
    )
    correct_order: int | None = Field(
        description="правильный порядок. для вопросов с определением правильного порядка."
    )
    is_correct: bool | None = Field(
        description="флаг верного вопроса. для вопросов с выбором вариантов ответа"
    )


class AnswerCondition(BaseSchemeCondition):
    id: int = Field(description="ID ответа")


class AnswerFilter(BaseSchemeFilter):
    question_id: int = Field(description="ID вопроса")
    side: AnswerMatchSide | None = Field(
        default=None,
        description="сторона: левая/правая. для вопросов с сопоставлениями пар",
    )
    correct_order: int | None = Field(
        description="правильный порядок. для вопросов с определением правильного порядка."
    )
    is_correct: bool | None = Field(
        description="флаг верного вопроса. для вопросов с выбором вариантов ответа"
    )
