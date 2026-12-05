from pydantic import Field, model_validator
from controllers.schemes.base.base import (
    BaseSchemeResponse,
    BaseSchemeCreate,
    BaseSchemeEdit,
    BaseSchemeCondition,
    BaseSchemeFilter,
)


class QuestionSettingResponse(BaseSchemeResponse):
    point: int = Field(description="балл за верный ответ")
    penalty: float = Field(description="штраф за неверный ответ")
    partial_credit: bool = Field(
        description="при False необходимо выбрать только верные ответы"
    )


class QuestionSettingCreate(BaseSchemeCreate):
    point: float = Field(default=1.0, description="балл за верный ответ")
    penalty: float = Field(default=0.0, description="штраф за неверный ответ")
    partial_credit: bool = Field(
        default=False, description="при False необходимо выбрать только верные ответы"
    )


class QuestionSettingEdit(BaseSchemeEdit):
    point: int | None = Field(default=None)
    penalty: float | None = Field(default=None)
    partial_credit: bool | None = Field(default=None)

    @model_validator(mode="after")
    def validate_model(self):
        set_fields = [
            name for name in type(self).model_fields if getattr(self, name) is not None
        ]

        if len(set_fields) == 0:
            raise ValueError("")

        return self


class QuestionSettingCondition(BaseSchemeCondition):
    question_id: int


class QuestionSettingFilter(BaseSchemeFilter):
    point: int | None
    strict_assesment: bool | None
