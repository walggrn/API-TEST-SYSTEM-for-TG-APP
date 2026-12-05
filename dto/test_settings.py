from pydantic import model_validator
from dto.base.base import BasePatchDTO, BaseOneConditionDTO, BaseFilterDTO


class TestSettingPatchDTO(BasePatchDTO):
    is_private: bool | None = None
    private_key: str | None = None
    test_time_pass: int | None = None
    pass_percent: float | None = None
    can_review: bool | None = None
    limit_attempts: int | None = None

    @model_validator(mode="after")
    def validate_model(self):
        if (
            self.is_private is not None and not self.is_private
        ) and self.private_key is not None:
            raise ValueError("приватный ключ задается только для закрытого теста")
        return self


class TestSettingConditionDTO(BaseOneConditionDTO):
    test_id: int


class TestSettingFilterDTO(BaseFilterDTO):
    is_private: bool | None = None
    can_review: bool | None = None
    limit_attempts: int | None = None
    test_time_pass_less: int | None = None
    test_time_pass_more: int | None = None

    @model_validator(mode="after")
    def correctly_time_intervals(self):
        if (
            self.test_time_pass_less is not None
            and self.test_time_pass_more is not None
            and self.test_time_pass_more > self.test_time_pass_less
        ):
            raise ValueError()
        return self
