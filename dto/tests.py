from pydantic import model_validator
from dto.base.base import (
    BaseListItemDTO,
    BasePatchDTO,
    BaseOneConditionDTO,
    BaseFilterDTO,
)
from enums.test_filter import TopicSearchMode
from typing import List


class TestListItemDTO(BaseListItemDTO):
    key_name: str
    created_by: int
    created_at: int
    published_at: int
    title: str
    description: str | None


class TestPatchDTO(BasePatchDTO):
    title: str | None = None
    description: str | None = None


class TestConditionDTO(BaseOneConditionDTO):
    id: int | None = None
    key_name: str | None = None


class TestFilterDTO(BaseFilterDTO):
    topic_ids: List[int] | None = None
    topics_search_mode: TopicSearchMode | None
    created_by: int | None = None
    created_before: int | None = None
    created_after: int | None = None
    title: str | None = None

    @model_validator(mode="after")
    def correctly_time_intervals(self):
        if (
            self.created_before is not None
            and self.created_after is not None
            and self.created_after > self.created_before
        ):
            raise ValueError()
        return self
