from dataclasses import dataclass, replace
from domain.base.base import BaseDomain
from domain.exceptions.exceptions import (
    EmptyFieldError,
    WrongFieldFormatError,
    ConflictError,
)
from enums.sessions import SessionState, SessionResult


@dataclass(frozen=True, kw_only=True)
class SessionDomain(BaseDomain):
    id: int | None = None
    user_tg_id: int
    test_key_name: str
    current_question_id: int | None = None
    state: SessionState = SessionState.IN_PROGRESS
    started_at: int
    expires_at: int | None = None
    fineshed_at: int | None = None
    progress_percent: float = 0.0
    result: SessionResult | None = None
    total_points: float | None = None
    total_percent: float | None = None

    def __post_init__(self):
        pass

    def set_new_state(self, new_state: SessionState):
        if self.state != SessionState.IN_PROGRESS:
            raise ConflictError("сессия уже завершена или просрочена.")
        return replace(self, state=new_state)

    def set_other_question_id(self, question_id: int):
        if question_id < 0:
            raise WrongFieldFormatError("нелегитимный ID")
        if self.current_question_id == question_id:
            raise ConflictError("вопрос уже используется")
        return replace(self, current_qustion_id=question_id)
