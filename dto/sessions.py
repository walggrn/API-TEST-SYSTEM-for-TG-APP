from pydantic import model_validator
from enums.sessions import SessionState
from dto.base.base import BasePatchDTO, BaseOneConditionDTO, BaseFilterDTO


class SessionPatchDTO(BasePatchDTO):
    finished_at: int | None = None
    progress_percent: float | None = None
    total_points: float | None = None
    total_percent: float | None = None


class SessionConditionDTO(BaseOneConditionDTO):
    id: int


class SessionFilterDTO(BaseFilterDTO):
    user_tg_id: int | None = None
    test_key_name: str | None = None
    started_before: int | None = None
    started_after: int | None = None
    state: SessionState | None = None

    @model_validator(mode="after")
    def correctly_time_intervals(self):
        if (
            self.started_before is not None
            and self.started_after is not None
            and self.started_after > self.started_before
        ):
            raise ValueError("Некорректные временные рамки!")
        return self
