from dataclasses import dataclass, replace
from typing import Self
from domain.base.base import BaseDomain
from domain.exceptions.exceptions import (
    IDExistsButObjectNotCreated,
    ConflictError,
)
from enums.sessions import SessionState


@dataclass(frozen=True, kw_only=True)
class SessionDomain(BaseDomain):
    id: int | None = None
    user_tg_id: int
    test_key_name: str
    question_ids: tuple[int, ...]
    current_position: int = 0
    progress_percent: float = 0.0
    state: SessionState = SessionState.IN_PROGRESS
    started_at: int
    expires_at: int | None = None
    fineshed_at: int | None = None

    def __post_init__(self):
        self._validate_int_field("user_tg_id", self.user_tg_id, 0)
        self._validate_string_field("test_key_name", self.test_key_name, 16, 16)
        self._validate_int_field("len_question_ids", len(self.question_ids), 1)
        for q_id in self.question_ids:
            self._validate_int_field("question_id", q_id, 0)
            if self.question_ids.count(q_id) != 1:
                raise ConflictError("вопрос повторяется!")
        self._validate_int_field(
            "current_position", self.current_position, 0, len(self.question_ids) - 1
        )
        self._validate_int_field("started_at", self.started_at, 0)
        self._validate_float_field(
            "progress_percent", self.progress_percent, 0.0, 100.0
        )
        if self.expires_at is not None:
            self._validate_int_field(
                "expires_at",
                self.expires_at,
                self.started_at,
                self.started_at + 7 * 24 * 60 * 60,
            )
        if self.fineshed_at is not None:
            self._validate_int_field("fineshed_at", self.fineshed_at, self.started_at)

    def validate_to_create(self):
        if self.id is not None:
            raise IDExistsButObjectNotCreated()
        

    def go_back(self):
        if self.current_position == 0:
            raise ConflictError("")
        return replace(self, current_position=self.current_position - 1)

    def go_ahead(self):
        if self.current_position == len(self.question_ids) - 1:
            raise ConflictError("")
        return replace(self, current_position=self.current_position + 1)

    def add_progress(self):
        return replace(
            self, progress_percent=self.progress_percent + 1 / len(self.question_ids)
        )

    def finish(self, now: int):
        if now < self.started_at:
            raise ConflictError("")
        if self.state != SessionState.IN_PROGRESS:
            raise ConflictError("")
        return replace(self, fineshed_at=now, state=SessionState.FINISHED)

    def abort(self, now: int):
        if now < self.started_at:
            raise ConflictError("")
        if self.state != SessionState.IN_PROGRESS:
            raise ConflictError("")
        return replace(self, state=SessionState.ABORTED)
