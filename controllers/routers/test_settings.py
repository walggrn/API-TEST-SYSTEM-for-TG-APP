from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from controllers.security.auth import get_user
from controllers.security.has_access import is_active_user
from controllers.deps import get_session_factory
from controllers.schemes.test_setting import (
    TestSettingResponse,
    TestSettingEdit,
    TestSettingCondition,
)
from services.test_settings import TestSettingService
from domain.test_settings import TestSettingDomain
from domain.users import UserDomain
from dto.test_settings import TestSettingConditionDTO

answer_router = APIRouter(
    prefix="/test/setting", dependencies=[Depends(is_active_user)]
)


@answer_router.get(
    "/",
    response_model=TestSettingResponse,
)
async def get(
    condition: TestSettingCondition,
    session_factory: async_sessionmaker[AsyncSession] = Depends(get_session_factory),
    this_user: UserDomain = Depends(get_user),
):
    return await TestSettingService(session_factory).get(
        TestSettingConditionDTO.model_validate(condition), this_user
    )


@answer_router.put(path="/edit", response_model=TestSettingResponse)
async def edit(
    condition: TestSettingCondition,
    data: TestSettingEdit,
    session_factory: async_sessionmaker[AsyncSession] = Depends(get_session_factory),
    this_user: UserDomain = Depends(get_user),
):
    return await TestSettingService(session_factory).edit(
        TestSettingConditionDTO.model_validate(condition),
        TestSettingDomain(**data.model_dump()),
        this_user,
    )
