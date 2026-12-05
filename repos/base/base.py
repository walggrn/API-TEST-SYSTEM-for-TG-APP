from abc import ABC, abstractmethod
from dataclasses import fields
from sqlalchemy import select, ColumnElement, func, Table
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, TypeVar, Generic, Type
from domain.base.base import BaseDomain
from dto.base.base import BaseOneConditionDTO, BaseFilterDTO
from dto.base.page import PageSettingDTO, PageDTO

Domain = TypeVar("Domain", bound=BaseDomain)
ConditionDTO = TypeVar("ConditionDTO", bound=BaseOneConditionDTO)
FilterDTO = TypeVar("FilterDTO", bound=BaseFilterDTO)


class IRepository(ABC, Generic[Domain, ConditionDTO, FilterDTO]):
    """
    Интерфейс репозитория
    """

    def __init__(self, session: AsyncSession, domain: Type[Domain], table: Table):
        self._session = session
        self._domain: Type[Domain] = domain
        self._table: Table = table

    @abstractmethod
    async def get(self, condition: ConditionDTO) -> Domain | None: ...

    @abstractmethod
    async def list(
        self,
        filters: FilterDTO | None = None,
        page_setting: PageSettingDTO | None = None,
    ) -> List[Domain]: ...

    @abstractmethod
    async def add(self, domain: Domain) -> Domain: ...

    @abstractmethod
    async def edit(self, id: int, domain: Domain) -> Domain | None: ...

    @abstractmethod
    async def delete(self, id: int) -> bool: ...

    @abstractmethod
    async def _get_domain(self, condition: ConditionDTO) -> Domain | None: ...

    @abstractmethod
    async def _count(self, filters: FilterDTO | None = None) -> int: ...

    def _get_condition(self, condition: ConditionDTO) -> ColumnElement[bool]:
        raise NotImplementedError

    def _build_filter_conditions(self, filters: FilterDTO) -> List[ColumnElement[bool]]:
        raise NotImplementedError


class BaseRepository(IRepository[Domain, ConditionDTO, FilterDTO]):
    def __init__(self, db_session: AsyncSession, domain: type[Domain], table: Table):
        super().__init__(db_session, domain, table)

    async def get(self, condition: ConditionDTO) -> Domain | None:
        item = await self._get_domain(condition)
        return item

    async def list(
        self,
        filters: FilterDTO | None = None,
        page_setting: PageSettingDTO | None = None,
    ) -> PageDTO[Domain]:
        stmnt = select(self._domain)
        if filters is not None:
            stmnt = stmnt.where(*self._build_filter_conditions(filters))
        page = page_setting or PageSettingDTO()
        stmnt = (
            stmnt.order_by(*self._table.primary_key)
            .offset(page.offset)
            .limit(page.limit)
        )
        res = await self._session.execute(stmnt)
        items = res.scalars()
        total = await self._count(filters)
        return PageDTO(
            items=[item for item in items],
            number_page=page.number_page,
            size_per_page=page.size_per_page,
            total_items=total,
        )

    async def add(self, domain: Domain) -> Domain:
        self._session.add(domain)
        await self._session.flush()
        return domain

    async def add_many(self, domains: List[Domain]) -> List[Domain]:
        self._session.add_all(domains)
        await self._session.flush()
        return domains

    async def edit(self, domain: Domain) -> Domain:
        merged = await self._session.merge(domain)
        await self._session.flush()
        return merged

    async def delete(self, condition: ConditionDTO) -> bool:
        item = await self._get_domain(condition)
        if item is None:
            return False
        await self._session.delete(item)
        return True

    async def _get_domain(self, condition: ConditionDTO) -> Domain | None:
        res = await self._session.execute(
            select(self._domain).where(self._get_condition(condition))
        )
        return res.scalar_one_or_none()

    async def _count(self, filters: FilterDTO | None = None) -> int:
        stmnt = select(func.count()).select_from(self._domain)
        if filters is not None:
            stmnt = stmnt.where(*self._build_filter_conditions(filters))
        return (await self._session.execute(stmnt)).scalar_one()

    def _get_condition(self, condition: ConditionDTO) -> ColumnElement[bool]:
        raise NotImplementedError("Определяется в наследниках.")

    def _build_filter_conditions(self, filters: FilterDTO) -> List[ColumnElement[bool]]:
        raise NotImplementedError("Определяется в наследниках.")
