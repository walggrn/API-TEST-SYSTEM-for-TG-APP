from controllers.schemes.base.base import (
    BaseSchemeResponse,
    BaseSchemeCreate,
    BaseSchemeEdit,
    BaseSchemeCondition,
    BaseSchemeFilter,
)
from controllers.schemes.questions import QuestionPassResponse
from enums.sessions import SessionState


class SessionResponse(BaseSchemeResponse):
    id: int
    tg_id: int
    test_key_name: str
    state: SessionState
    started_at: int
    expires_at: int | None = None
    fineshed_at: int | None = None
    progress_percent: float = 0.0
    result: float | None = None


class SessionQuestionResponse(BaseSchemeResponse):
    session_id: int
    question: QuestionPassResponse


class SessionCreate(BaseSchemeCreate):
    test_key_name: int


class SessionCondition(BaseSchemeCondition):
    id: int


class SessionFilter(BaseSchemeFilter):
    tg_id: int | None = None
    test_key_name: int | None = None
    started_before: int | None = None
    started_after: int | None = None
    state: SessionState | None = None
