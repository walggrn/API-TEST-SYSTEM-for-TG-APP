from dataclasses import dataclass
from typing import Self
from domain.base.base import BaseDomain
from domain.exceptions.exceptions import (
    ConflictError,
)


@dataclass(frozen=True, kw_only=True)
class TestSettingDomain(BaseDomain):
    test_id: int  # идентификатор теста
    is_private: bool = False  # тест является закрытым?
    private_key: str | None = None  # секретный ключ для прохождения теста
    test_pass_time: int | None = None  # ограничение по времени прохождения теста
    can_view_received_points: bool = (
        False  # пользователь может посмотреть результат своих ответов(верно/неверно)
    )
    pass_percent: float | None = None  # процент баллов от максимума для прохождения
    limit_attempts: int | None = None  # ограничение количества попыток для прохождения
    fixed_question_positions: bool = (
        False  # вопросы показываются согласно их выбранному порядку, иначе рандомно
    )

    def __post_init__(self):
        if self.is_private and self.private_key is None:
            raise ConflictError("не задан секретный ключ")
        if not self.is_private and self.private_key is not None:
            raise ConflictError("секретный ключ задается только для закрытого теста")
        if self.test_pass_time is not None:
            self._validate_int_field(
                "test_pass_time", self.test_pass_time, 300, 7 * 24 * 60 * 60
            )
        if self.pass_percent is not None:
            self._validate_float_field("pass_percent", self.pass_percent, 10.0, 100.0)
        if self.limit_attempts is not None:
            self._validate_int_field("limit_attempts", self.limit_attempts, 1, 10)

    def set_edited_fields(self, edited_fields: dict) -> Self:
        return super().set_edited_fields(edited_fields)
