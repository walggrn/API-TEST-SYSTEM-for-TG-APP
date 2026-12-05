from dataclasses import dataclass
from domain.base.base import BaseDomain
from typing import List


@dataclass
class PageSettingDTO:
    number_page: int = 1
    size_per_page: int = 20

    def __post_init__(self):
        if self.number_page < 0:
            raise ValueError("")
        if 5 > self.size_per_page or self.size_per_page > 100:
            raise ValueError("")

    @property
    def offset(self) -> int:
        return (self.number_page - 1) * self.size_per_page

    @property
    def limit(self) -> int:
        return self.size_per_page


@dataclass
class PageDTO[Domain: BaseDomain]:
    items: List[Domain]
    number_page: int
    size_per_page: int
    total_items: int

    @property
    def total_pages(self):
        return (self.total_items + self.size_per_page - 1) // self.size_per_page

    @property
    def has_next(self):
        return self.number_page < self.total_pages

    @property
    def has_prev(self):
        return self.number_page > 0

    @property
    def is_empty(self):
        return self.total_items == 0
