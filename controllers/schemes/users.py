from pydantic import Field, model_validator
from controllers.schemes.base.base import (
    BaseSchemeResponse,
    BaseSchemeCreate,
    BaseSchemeEdit,
    BaseSchemeCondition,
    BaseSchemeFilter,
)
from enums.users import UserRole


class UserResponse(BaseSchemeResponse):
    tg_id: int = Field(description="ID аккаунта телеграмм")
    tg_username: str | None = Field(description="Username аккаунта телеграмм")
    tg_first_name: str = Field(description="Имя пользователя телеграмм")
    tg_last_name: str | None = Field(description="Фамилия пользователя телеграмм")
    created_at: int = Field(description="Timestamp регистрации")
    is_blocked: bool = Field(description="Флаг блокировки пользователя")
    role: UserRole = Field(
        description="Enum роль пользователя('common', 'moderator', 'admin')"
    )


class UserCreate(BaseSchemeCreate):
    tg_id: int = Field(description="ID аккаунта телеграмм")
    tg_username: str | None = Field(
        description="Username аккаунта телеграмм", max_length=32
    )
    tg_first_name: str = Field(description="Имя пользователя телеграмм", max_length=64)
    tg_last_name: str | None = Field(
        description="Фамилия пользователя телеграмм", max_length=64
    )


class UserEdit(BaseSchemeEdit):
    tg_id: int = Field(description="ID аккаунта телеграмм")
    role: UserRole = Field(
        description="Enum роль пользователя('common', 'moderator', 'admin')"
    )


class UserCondition(BaseSchemeCondition):
    tg_id: int = Field(description="ID аккаунта телеграмм")


class UserFilter(BaseSchemeFilter):
    tg_username: str | None = Field(
        description="фильтрация по username аккаунта телеграмм", max_length=32
    )
    tg_first_name: str | None = Field(
        description="фильтрация по имени пользователя телеграмм", max_length=64
    )
    tg_last_name: str | None = Field(
        description="фильтрация по фамилии пользователя телеграмм", max_length=64
    )
    role: UserRole | None = Field(
        description="фильтрация по enum роли пользователя('common', 'moderator', 'admin')"
    )
    created_before: int | None = Field(
        description="фильтрация по времени регистрации ДО"
    )
    created_after: int | None = Field(
        description="фильтрация по времени регистрации ПОСЛЕ"
    )
    is_blocked: bool | None = Field(
        description="фильтрация по флагу блокировки пользователя"
    )

    @model_validator(mode="after")
    def correctly_time_intervals(self):
        if (
            self.created_before is not None
            and self.created_after is not None
            and self.created_after > self.created_before
        ):
            raise ValueError()
        return self
