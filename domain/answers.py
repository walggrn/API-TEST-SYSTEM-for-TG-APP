from dataclasses import dataclass, replace
from typing import Self
from domain.base.base import BaseDomain
from domain.exceptions.exceptions import (
    EmptyFieldError,
    WrongFieldFormatError,
    ConflictError,
)
from dto.answers import AnswerPatchDTO
from enums.answers import AnswerContentType, AnswerMatchSide


@dataclass(frozen=True, kw_only=True)
class AnswerDomain(BaseDomain):
    id: int | None = None
    question_id: int | None = None
    content_type: AnswerContentType = AnswerContentType.TEXT
    side: AnswerMatchSide | None = None
    content: str  # длина до 1024
    display_order: int | None = None  # порядок отображения в вопросе(от 0)
    correct_order: int | None = None  # правильный порядок(для вопроса про порядок)
    is_correct: bool | None = (
        None  # флаг вопрос верный(для вопроса с выбором вариантов)
    )

    def validate_to_add_model(self) -> None:
        pass

    def set_edited_fields(self, edited_fields: AnswerPatchDTO) -> Self:
        return replace(self, **edited_fields.model_dump(exclude_none=True))

    @classmethod
    def for_choice(
        cls,
        question_id: int | None,
        content_type: AnswerContentType,
        content: str,
        display_order: int,
        is_correct: bool,
    ):
        if question_id is not None and question_id < 0:
            raise ConflictError("ID вопроса не может быть отрицательным")
        
        if (len_content := len(content.strip())) == 0:
            raise EmptyFieldError("поле текста(url) обязательно")
        if len_content > 1024:
            raise WrongFieldFormatError("поле текста(url) не может превышать 1024 символа")
        
        if display_order < 0:
            raise WrongFieldFormatError(
                "порядок отображения ответа должен начинаться с 0"
            )
        return AnswerDomain(
            question_id=question_id,
            content_type=content_type,
            content=content,
            display_order=display_order,
            is_correct=is_correct,
        )

    @classmethod
    def for_input(cls, question_id: int, content: str):
        if question_id < 0:
            raise ConflictError("ID вопроса не может быть отрицательным")
        if len(content.strip()) == 0:
            raise EmptyFieldError("поле текста обязательно")
        return AnswerDomain(
            question_id=question_id,
            content_type=AnswerContentType.TEXT,
            content=content,
            display_order=0,
        )

    @classmethod
    def for_order(
        cls,
        question_id: int,
        content_type: AnswerContentType,
        content: str,
        display_order: int,
        correct_order: int,
    ):
        if question_id < 0:
            raise ConflictError("ID не может быть отрицательным")
        if len(content.strip()) == 0:
            raise EmptyFieldError("поле текста обязательно")
        if display_order < 0:
            raise WrongFieldFormatError("")
        if correct_order < 0:
            raise WrongFieldFormatError("")
        return AnswerDomain(
            question_id=question_id,
            content_type=content_type,
            content=content,
            display_order=display_order,
            correct_order=correct_order,
        )

    @classmethod
    def for_match(
        cls,
        question_id: int | None,
        content_type: AnswerContentType,
        side: AnswerMatchSide,
        content: str,
        display_order: int,
    ):
        if question_id is not None and question_id < 0:
            raise ConflictError("ID не может быть отрицательным")
        if len(content.strip()) == 0:
            raise EmptyFieldError("поле текста обязательно")
        if display_order < 0:
            raise WrongFieldFormatError("")
        return AnswerDomain(
            question_id=question_id,
            content_type=content_type,
            side=side,
            content=content,
            display_order=display_order,
        )

    def set_question_id(self, question_id: int):
        if question_id < 0:
            raise WrongFieldFormatError()
        return replace(self, question_id=question_id)
