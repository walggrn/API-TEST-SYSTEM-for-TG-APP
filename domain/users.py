from dataclasses import dataclass, replace, fields
from typing import Self
from domain.base.base import BaseDomain
from domain.exceptions.exceptions import RuntimeError, EditFieldError
from dto.users import UserPatchDTO
from enums.users import UserRole


@dataclass(frozen=True, kw_only=True)
class UserDomain(BaseDomain):
    id: int | None = None
    tg_id: int
    tg_username: str | None = None
    tg_first_name: str
    tg_last_name: str | None = None
    role: UserRole = UserRole.COMMON_USER
    created_at: int
    is_blocked: bool = False

    def __post_init__(self):
        self._validate_digit_field("tg_id", self.tg_id, 0)
        if self.tg_username is not None:
            self._validate_string_field("tg_username", self.tg_username, 1, 64)
        self._validate_string_field("tg_first_name", self.tg_first_name, 1, 64)
        if self.tg_last_name is not None:
            self._validate_string_field("tg_last_name", self.tg_last_name, 1, 64)

    def validate_to_add_model(self) -> None:
        if self.id is not None:
            raise RuntimeError("объект не должен обладать id перед добавлением")
        if self.is_blocked:
            raise RuntimeError("новый пользователь не может быть заблокирован")

    def set_edited_fields(self, edited_fields: UserPatchDTO) -> Self:
        return replace(self, **edited_fields.model_dump(exclude_none=True))

    def block(self):
        if self.is_blocked:
            raise EditFieldError(
                "попытка заблокировать пользователя, который уже заблокирован."
            )
        return replace(self, is_blocked=True)

    def unblock(self):
        if not self.is_blocked:
            raise EditFieldError(
                "попытка разблокировать пользователя, который активен."
            )
        return replace(self, is_blocked=False)

    def set_new_role(self, new_role: UserRole):
        if self.role == new_role:
            raise EditFieldError("пользователь уже обладает этой ролью.")
        return replace(self, role=new_role)
