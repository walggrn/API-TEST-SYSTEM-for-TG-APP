from dataclasses import dataclass, replace
from domain.base.base import BaseDomain
from domain.exceptions.exceptions import RuntimeError
from dto.topics import TopicPatchDTO
from typing import Self


@dataclass(frozen=True, kw_only=True)
class TopicDomain(BaseDomain):
    id: int | None = None
    name: str

    def __post_init__(self):
        self._validate_string_field("name", self.name, 1, 32)

    def validate_to_add_model(self) -> None:
        if self.id is not None:
            raise RuntimeError("поле id не None при добавлении объекта")

    def set_edited_fields(self, edited_fields: TopicPatchDTO) -> Self:
        return replace(self, **edited_fields.model_dump(exclude_none=True))
