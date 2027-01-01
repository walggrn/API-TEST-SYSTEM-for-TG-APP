from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from domain.test_settings import TestSettingDomain
from domain.users import UserDomain
from dto.tests import (
    TestConditionDTO,
)
from dto.tests import TestConditionDTO
from dto.test_settings import TestSettingConditionDTO
from repos.uow.base.uow import SqlAlchemyUnitOfWork
from services.exceptions.exceptions import NotFoundError, ForbiddenError, ConflictError
from enums.users import UserRole


class TestSettingService:
    def __init__(self, session_factory: async_sessionmaker[AsyncSession]):
        self._session_factory = session_factory

    async def get(
        self, condition: TestSettingConditionDTO, user: UserDomain
    ) -> TestSettingDomain | None:
        async with SqlAlchemyUnitOfWork(self._session_factory) as uow:
            t_setting = await uow.test_settings.get(condition)
            if t_setting is not None:
                test = await uow.tests.get(TestConditionDTO(id=t_setting.test_id))
                if not (
                    user.role in (UserRole.MODERATOR, UserRole.ADMIN)
                    or test.created_by == user.id
                ):
                    t_setting = t_setting.get_public_view()
                return t_setting
            raise NotFoundError()

    async def edit(
        self,
        condition: TestSettingConditionDTO,
        data: TestSettingDomain,
        user: UserDomain,
    ) -> TestSettingDomain:
        async with SqlAlchemyUnitOfWork(self._session_factory) as uow:
            t_setting = await uow.test_settings.get(condition)
            if t_setting is not None:
                test = await uow.tests.get(TestConditionDTO(id=t_setting.test_id))
                if test.published_at is not None:
                    raise ConflictError()
                if test.created_by != user.id:
                    raise ForbiddenError()
                updated_t_setting = await uow.test_settings.edit(
                    condition,
                    data,
                )
                if updated_t_setting is not None:
                    await uow.commit()
                    return updated_t_setting
            raise NotFoundError()
