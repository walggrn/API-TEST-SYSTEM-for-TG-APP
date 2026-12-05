from pydantic import Field
from controllers.schemes.base.base import (
    BaseSchemeResponse,
    BaseSchemeCreate,
    BaseSchemeEdit,
    BaseSchemeCondition,
    BaseSchemeFilter,
)


class TestSettingResponse(BaseSchemeResponse):
    test_id: int = Field()
    is_public: bool = Field()
    private_key: str = Field()
    test_pass_time: int = Field()
    can_review: bool = Field()
    limit_attempts: int = Field()


class TestSettingCreate(BaseSchemeCreate):
    is_public: bool = Field(default=True)
    private_key: str | None = Field(default=None)
    test_pass_time: int | None = Field(default=None)
    can_review: bool = Field(default=True)
    limit_attempts: int | None = Field(default=None)


class TestSettingEdit(BaseSchemeEdit):
    test_id: int = Field()
    is_public: bool | None = Field(default=None)
    private_key: str | None = Field(default=None)
    test_pass_time: int | None = Field(default=None)
    can_review: bool | None = Field(default=True)
    pass_percent: float | None = Field(default=None)
    limit_attempts: int | None = Field(default=None)


class TestSettingCondition(BaseSchemeCondition):
    test_id: int


class TestSettingFilter(BaseSchemeFilter):
    is_public: bool | None
    can_review: bool | None
    limit_attempts: int | None
    test_time_pass_less: int | None
    test_time_pass_more: int | None
