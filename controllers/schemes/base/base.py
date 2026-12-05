from pydantic import BaseModel, ConfigDict, model_validator


class BaseScheme(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class BaseSchemeResponse(BaseScheme):
    """
    Базовая схема ответа клиенту
    """


class BaseSchemeCreate(BaseScheme):
    """
    Базовая схема создания объекта
    """


class BaseSchemeEdit(BaseScheme):
    """
    Базовая схема изменения объекта
    """


class BaseSchemeCondition(BaseScheme):
    """
    Базовая схема для поиска одного объекта
    """

    @model_validator(mode="after")
    def validate_exactly_one(self):
        set_fields = [
            name for name in type(self).model_fields if getattr(self, name) is not None
        ]

        if len(set_fields) == 0:
            raise ValueError("Нужно указать хотя бы одно поле для поиска")
        if len(set_fields) > 1:
            raise ValueError("Можно указать только одно поле для поиска")

        return self


class BaseSchemeFilter(BaseScheme):
    """
    Базовая схема для фильтрации списка данных
    """
