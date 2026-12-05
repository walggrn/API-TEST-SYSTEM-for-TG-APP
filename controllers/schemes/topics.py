from pydantic import Field
from controllers.schemes.base.base import (
    BaseSchemeResponse,
    BaseSchemeCreate,
    BaseSchemeEdit,
    BaseSchemeCondition,
    BaseSchemeFilter,
)


class TopicResponse(BaseSchemeResponse):
    id: int = Field(description="ID темы")
    name: str = Field(description="название темы")


class TopicCreate(BaseSchemeCreate):
    name: str = Field(min_length=1, max_length=64, description="название темы")


class TopicEdit(BaseSchemeEdit):
    name: str = Field(min_length=1, max_length=64, description="название темы")


class TopicCondition(BaseSchemeCondition):
    id: int = Field(description="ID темы")


class TopicFilter(BaseSchemeFilter):
    name: str = Field(
        min_length=1, max_length=64, description="фильтрация по названию темы"
    )
