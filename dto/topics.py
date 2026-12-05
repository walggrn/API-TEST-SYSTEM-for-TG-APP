from dto.base.base import BasePatchDTO, BaseOneConditionDTO, BaseFilterDTO


class TopicPatchDTO(BasePatchDTO):
    name: str


class TopicConditionDTO(BaseOneConditionDTO):
    id: int


class TopicFilterDTO(BaseFilterDTO):
    name: str
