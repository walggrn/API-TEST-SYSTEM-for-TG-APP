from controllers.schemes.base.base import BaseScheme, BaseSchemeResponse


class PageSetting(BaseScheme):
    number_page: int
    size: int


class PageResponse[SchemeResponse: BaseSchemeResponse](BaseScheme):
    items: list[SchemeResponse]
    number_page: int
    size_per_page: int
    total_items: int
    total_pages: int
    has_prev: bool
    has_next: bool
