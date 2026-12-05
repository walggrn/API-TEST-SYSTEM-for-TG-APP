from dataclasses import dataclass, replace
from typing import Self
from domain.base.base import BaseDomain
from domain.exceptions.exceptions import (
    ConflictError,
    RuntimeError,
    WrongFieldFormatError,
)
from dto.test_settings import TestSettingPatchDTO


@dataclass(frozen=True, kw_only=True)
class TestSettingDomain(BaseDomain):
    test_id: int | None = None
    is_private: bool = False
    private_key: str | None = None
    test_pass_time: int | None = None
    can_review: bool = True
    pass_percent: float | None = None
    limit_attempts: int | None = None

    def __post_init__(self):
        if self.is_private and self.private_key is None:
            raise ConflictError("")
        if not self.is_private and self.private_key is not None:
            raise ConflictError("")
        if self.test_pass_time is not None:
            self._validate_digit_field(
                "test_pass_time", self.test_pass_time, 300, 7 * 24 * 60 * 60
            )
        if self.pass_percent is not None:
            self._validate_digit_field("pass_percent", self.pass_percent, 10.0, 100.0)
        if self.limit_attempts is not None:
            self._validate_digit_field("limit_attempts", self.limit_attempts, 1, 10)

    def validate_to_add_model(self) -> None:
        if self.test_id is None:
            raise RuntimeError()

    def set_edited_fields(self, edited_fields: TestSettingPatchDTO) -> Self:
        return replace(self, **edited_fields.model_dump(exclude_none=True))

    def set_test_id(self, test_id: int):
        if test_id < 0:
            raise WrongFieldFormatError()
        return replace(self, test_id=test_id)

    def get_public_view(self):
        """возвращает настройки теста при просмотре не создателем теста"""
        return replace(self, private_key=None)
