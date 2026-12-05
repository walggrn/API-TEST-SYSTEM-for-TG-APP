from pydantic import model_validator
from dto.base.base import BasePatchDTO, BaseOneConditionDTO, BaseFilterDTO
from enums.users import UserRole


class UserPatchDTO(BasePatchDTO):
    tg_username: str | None = None
    tg_first_name: str | None = None
    tg_second_name: str | None = None


class UserConditionDTO(BaseOneConditionDTO):
    id: int | None = None
    tg_id: int | None = None


class UserFilterDTO(BaseFilterDTO):
    tg_username: str | None = None
    tg_first_name: str | None = None
    tg_last_name: str | None = None
    role: UserRole | None = None
    created_before: int | None = None
    created_after: int | None = None
    is_blocked: bool | None = None

    @model_validator(mode="after")
    def correctly_time_intervals(self):
        if (
            self.created_before is not None
            and self.created_after is not None
            and self.created_after > self.created_before
        ):
            raise ValueError()
        return self
