from pydantic import BaseModel, ConfigDict, model_validator


class BaseListItemDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class BasePatchDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    @model_validator(mode="after")
    def validate_fields(self):
        set_fields = [
            name for name in type(self).model_fields if getattr(self, name) is not None
        ]
        if len(set_fields) == 0:
            raise ValueError("Нужно указать хотя бы одно поле для поиска")
        return self


class BaseOneConditionDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    @model_validator(mode="after")
    def validate_fields(self):
        set_fields = [
            name for name in type(self).model_fields if getattr(self, name) is not None
        ]

        if len(set_fields) == 0:
            raise ValueError("Нужно указать хотя бы одно поле для поиска")
        if len(set_fields) > 1:
            raise ValueError("Можно указать только одно поле для поиска")

        return self


class BaseMultipleConditionsDTO(BaseOneConditionDTO):
    @model_validator(mode="after")
    def validate_fields(self):
        set_fields = [
            name for name in type(self).model_fields if getattr(self, name) is not None
        ]

        if len(set_fields) == 0:
            raise ValueError
        if len(set_fields) != len(type(self).model_fields):
            raise ValueError

        return self


class BaseFilterDTO(BaseModel):
    """
    Базовый DTO класс для фильтрации сущностей.
    """

    pass
