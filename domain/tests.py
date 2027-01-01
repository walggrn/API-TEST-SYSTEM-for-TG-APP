from dataclasses import dataclass, replace
from typing import Self
from domain.base.base import BaseDomain
from domain.exceptions.exceptions import EditFieldError, RuntimeError, ConflictError
from domain.test_settings import TestSettingDomain
from domain.questions import BaseQuestionDomain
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

    setting: TestSettingDomain
    questions: tuple[BaseQuestionDomain, ...] = ()

    def __post_init__(self):
        self._validate_string_field("key_name", self.key_name, 16, 16)
        self._validate_string_field("title", self.title, 1, 32, False)
        if self.description is not None:
            self._validate_string_field("description", self.description, 1, 256, False)

    def validate_to_create(self):
        if self.id is not None:
            raise RuntimeError("id поле")
        if self.published_at is not None:
            raise RuntimeError("published_at не используемое поле для создания теста")
        if self.hide_at is not None:
            raise RuntimeError("deleted_at не используемое поле для создания теста")

    def set_edited_fields(self, edited_fields: dict) -> Self:
        return super().set_edited_fields(edited_fields)

    def hide(self, now: int):
        if self.published_at is None:
            raise ConflictError("скрыть можно только опубликованный тест")
        if self.hide_at is not None:
            raise EditFieldError("тест уже скрыт")
        return replace(self, hide_at=now)

    def show(self):
        if self.hide_at is None:
            raise EditFieldError("тест не скрыт")
        return replace(self, hide_at=None)

    def publish(self, now: int):
        if self.published_at is not None:
            raise EditFieldError("тест уже является публичным")
        d_orders = set()
        for q in self.questions:
            if q.order_in_test in d_orders:
                raise
            d_orders.add(q.order_in_test)
            q.ready_to_publish()
        return replace(self, published_at=now)
