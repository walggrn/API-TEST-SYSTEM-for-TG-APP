from dataclasses import dataclass, replace
from abc import ABC, abstractmethod
from domain.exceptions.exceptions import (
    StartsWithSpaceError,
    EndsWithSpaceError,
    HaveSpaceError,
    EmptyFieldError,
    WrongFieldFormatError,
)
from typing import Self


@dataclass(frozen=True, kw_only=True)
class BaseDomain(ABC):
    @abstractmethod
    def validate_to_create(self):
        raise NotImplementedError("")

    def set_edited_fields(self, edited_fields: dict) -> Self:
        return replace(self, **edited_fields)

    def _validate_string_field(
        self,
        field_name: str,
        value: str,
        min_len: int,
        max_len: int,
        one_word: bool = True,
    ):
        if value == "":
            raise EmptyFieldError(f"поле {field_name} пустое")
        if value.startswith(" "):
            raise StartsWithSpaceError(
                f"поле {field_name} не может начинаться с пробела"
            )
        if value.endswith(" "):
            raise EndsWithSpaceError(
                f"поле {field_name} не может заканчиваться пробелом"
            )
        if one_word and value.count(" ") > 0:
            raise HaveSpaceError("")
        if (len_val := len(value)) < min_len:
            raise WrongFieldFormatError(
                f"минимальное количество символов для поля {field_name} - {min_len}, текущая длина - {len_val}"
            )
        if len_val > max_len:
            raise WrongFieldFormatError(
                f"максимальное количество символов для поля {field_name} - {max_len}, текущая длина - {len_val}"
            )

    def _validate_int_field(
        self,
        field_name: str,
        value: int,
        min_val: int,
        max_val: int | None = None,
    ) -> None:
        if value < min_val:
            raise WrongFieldFormatError(
                f"минимальное значение для поля {field_name} - {min_val}, текущее значение - {value}"
            )
        if max_val is not None and value > max_val:
            raise WrongFieldFormatError(
                f"максимальное значение для поля {field_name} - {max_val}, текущее значение - {value}"
            )

    def _validate_float_field(
        self,
        field_name: str,
        value: float,
        min_val: float,
        max_val: float | None = None,
    ) -> None:
        if value < min_val:
            raise WrongFieldFormatError(
                f"минимальное значение для поля {field_name} - {min_val}, текущее значение - {value}"
            )
        if max_val is not None and value > max_val:
            raise WrongFieldFormatError(
                f"максимальное значение для поля {field_name} - {max_val}, текущее значение - {value}"
            )
