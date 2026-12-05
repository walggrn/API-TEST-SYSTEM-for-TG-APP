from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from security.auth import get_user
from security.has_access import is_active_user, require_role
from controllers.deps import get_session_factory
from controllers.schemes.sessions import (
    SessionResponse,
    SessionCreate,
    SessionCondition,
    SessionFilter,
)
from controllers.schemes.base.pagination import PageSetting, PageResponse
from services.sessions import SessionService
from domain.sessions import SessionDomain
from domain.users import UserDomain
from dto.sessions import SessionConditionDTO, SessionFilterDTO
from dto.base.page import PageSettingDTO
from enums.users import UserRole

session_router = APIRouter(prefix="/sessions", dependencies=[Depends(is_active_user)])


@session_router.get(
    "/",
    response_model=SessionResponse,
)
async def get(
    condition: SessionCondition,
    session_factory: async_sessionmaker[AsyncSession] = Depends(get_session_factory),
    this_user: UserDomain = Depends(get_user),
):
    return await SessionService(session_factory).get(
        SessionConditionDTO.model_validate(condition), this_user
    )


@session_router.get(
    path="/page",
    response_model=PageResponse[SessionResponse],
)
async def list(
    filters: SessionFilter,
    page_setting: PageSetting | None,
    session_factory: async_sessionmaker[AsyncSession] = Depends(get_session_factory),
    this_user: UserDomain = Depends(get_user),
):
    page_setting_dto = (
        PageSettingDTO(**page_setting.model_dump())
        if page_setting is not None
        else PageSettingDTO()
    )
    return SessionService(session_factory).list(
        SessionFilterDTO.model_validate(filters), this_user, page_setting_dto
    )

@session_router.post(path="/")



@session_router.put(path="/edit", response_model=TestResponse | None)
async def edit(
    condition: TestCondition,
    data: TestEdit,
    session_factory: async_sessionmaker[AsyncSession] = Depends(get_session_factory),
    this_user: UserDTO = Depends(get_user),
):
    return await TestService(session_factory).edit(
        TestConditionDTO.model_validate(condition),
        TestDTO.model_validate(data),
        this_user,
    )


@session_router.delete(path="/delete", response_model=bool)
async def delete(
    condition: TestCondition,
    session_factory: async_sessionmaker[AsyncSession] = Depends(get_session_factory),
    this_user: UserDTO = Depends(get_user),
):
    return await TestService(session_factory).delete(
        TestConditionDTO.model_validate(condition), this_user
    )
