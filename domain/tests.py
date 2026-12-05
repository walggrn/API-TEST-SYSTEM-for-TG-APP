from dataclasses import dataclass, replace
from typing import Self
from domain.base.base import BaseDomain
from domain.exceptions.exceptions import EditFieldError, RuntimeError, ConflictError
from domain.test_settings import TestSettingDomain
from domain.questions import QuestionDomain
from domain.topics import TopicDomain
from dto.tests import TestPatchDTO
from utils.times import get_actual_timestamp


@dataclass(frozen=True, kw_only=True)
class TestDomain(BaseDomain):
    id: int | None = None
    key_name: str
    created_by: int
    created_at: int
    published_at: int | None = None
    hide_at: int | None = None
    title: str
    description: str | None = None

    setting_loaded: bool = False
    setting: TestSettingDomain | None = None
    questions_loaded: bool = False
    questions: tuple[QuestionDomain, ...] = ()
    topics_loaded: bool = False
    topics: tuple[TopicDomain, ...] = ()

    def __post_init__(self):
        self._validate_string_field("key_name", self.key_name, 16, 16)
        self._validate_string_field("title", self.title, 1, 32, False)
        if self.description is not None:
            self._validate_string_field("description", self.description, 1, 256, False)

    def validate_to_add_model(self) -> None:
        if self.id is not None:
            raise RuntimeError("id поле")
        if self.published_at is not None:
            raise RuntimeError("published_at не используемое поле для создания теста")
        if self.hide_at is not None:
            raise RuntimeError("deleted_at не используемое поле для создания теста")

    def set_edited_fields(self, edited_fields: TestPatchDTO) -> Self:
        return replace(self, **edited_fields.model_dump(exclude_none=True))

    def hide(self):
        if self.published_at is None:
            raise ConflictError("скрыть можно только опубликованный тест")
        if self.hide_at is not None:
            raise EditFieldError("тест уже скрыт")
        return replace(self, hide_at=get_actual_timestamp())

    def show(self):
        if self.hide_at is None:
            raise EditFieldError("тест не скрыт")
        return replace(self, hide_at=None)

    def set_questions(self, questions: tuple[QuestionDomain]):
        return replace(self, questions_loaded=True, questions=questions)

    def set_topics(self, topics: tuple[TopicDomain, ...]):
        return replace(self, topics_loaded=True, topics=topics)

    def publish(self, questions: tuple[QuestionDomain, ...]):
        if self.published_at is not None:
            raise EditFieldError("тест уже является публичным")
        for q in questions:
            q.validate_with_answers()
        return replace(self, published_at=get_actual_timestamp())
