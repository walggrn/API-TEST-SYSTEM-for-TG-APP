from pydantic import Field, model_validator
from controllers.schemes.base.base import (
    BaseSchemeResponse,
    BaseSchemeCreate,
    BaseSchemeEdit,
    BaseSchemeCondition,
    BaseSchemeFilter,
)
from controllers.schemes.test_setting import TestSettingCreate
from controllers.schemes.questions import QuestionCreate
from controllers.schemes.topics import TopicResponse
from enums.test_filter import TopicSearchMode
from typing import List


class TestResponse(BaseSchemeResponse):
    key_name: str = Field(
        description="сгенерированная уникальная последовательность(публичный ID теста)"
    )
    created_at: int = Field(description="время создания теста")
    created_by: int = Field(description="ID пользователя, создавший тест")
    title: str = Field(description="название теста")
    description: str | None = Field(default=None, description="описание теста")


class TestWithTopicsResponse(TestResponse):
    topics: List[TopicResponse]


class TestCreate(BaseSchemeCreate):
    title: str = Field(min_length=1, max_length=32, description="название теста")
    description: str | None = Field(
        default=None, max_length=256, description="описание теста"
    )
    setting: TestSettingCreate = Field(description="настройки теста")
    questions: list[QuestionCreate] = Field(description="вопросы теста")


class TestEdit(BaseSchemeEdit):
    title: str | None = Field(min_length=1, max_length=32, description="название теста")
    description: str | None = Field(
        default=None, max_length=256, description="описание теста"
    )


class TestCondition(BaseSchemeCondition):
    key_name: str = Field(description="поиск теста по публичному ID")


class TestFilter(BaseSchemeFilter):
    topic_ids: List[int] | None = Field(
        default=None, description="фильтрация по выбранным темам для теста"
    )
    topics_search_mode: TopicSearchMode | None = Field(
        default=None,
        description="фильтрация по выбранным темам для теста с несколькими/всеми совпадениями",
    )
    created_by: int | None = Field(
        default=None, description="фильтрация по создателю(ID пользователя)"
    )
    created_before: int | None = Field(
        default=None, description="фильтрация по времени создания ДО"
    )
    created_after: int | None = Field(
        default=None, description="фильтрация по времени создания ПОСЛЕ"
    )
    title: str | None = Field(
        default=None,
        min_length=1,
        max_length=32,
        description="фильтрация по названию теста",
    )

    @model_validator(mode="after")
    def validate_model(self):
        if self.topic_ids is not None:
            if len(self.topic_ids) != len(set(self.topic_ids)):
                raise ValueError("")
            if self.topics_search_mode is None:
                self.topics_search_mode = TopicSearchMode.ALL
        if (
            self.created_before is not None
            and self.created_after is not None
            and self.created_before < self.created_after
        ):
            raise ValueError("")
        return self
