from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from service.answers import AnswerService
from controllers.security.auth import get_user
from controllers.security.has_access import is_active_user
from controllers.deps import get_session_factory
from controllers.schemes.answers import (
    AnswerResponse,
    AnswerCreate,
    AnswerEdit,
    AnswerCondition,
    AnswerFilter,
)
from controllers.schemes.base.pagination import PageSetting, PageResponse
from dto.users import UserDTO
from dto.answers import AnswerDTO, AnswerConditionDTO, AnswerFilterDTO
from dto.base.page import PageSettingDTO

answer_router = APIRouter(prefix="/answers", dependencies=[Depends(is_active_user)])


@answer_router.get(
    "/",
    response_model=AnswerResponse,
)
async def get(
    condition: AnswerCondition,
    session_factory: async_sessionmaker[AsyncSession] = Depends(get_session_factory),
    this_user: UserDTO = Depends(get_user),
):
    return await AnswerService(session_factory).get(
        AnswerConditionDTO.model_validate(condition), this_user
    )


@answer_router.get(path="/page", response_model=PageResponse[AnswerResponse])
async def list(
    filters: AnswerFilter,
    page_setting: PageSetting | None,
    session_factory: async_sessionmaker[AsyncSession] = Depends(get_session_factory),
    this_user: UserDTO = Depends(get_user),
):
    page = (
        PageSettingDTO()
        if page_setting is None
        else PageSettingDTO(
            number_page=page_setting.number_page, size_per_page=page_setting.size
        )
    )
    return await AnswerService(session_factory).list(
        AnswerFilterDTO.model_validate(filters), page, this_user
    )


@answer_router.post(path="/new", response_model=AnswerResponse | None)
async def create(
    data: AnswerCreate,
    session_factory: async_sessionmaker[AsyncSession] = Depends(get_session_factory),
    this_user: UserDTO = Depends(get_user),
):
    return await AnswerService(session_factory).create(
        AnswerDTO.model_validate(data), this_user
    )


@answer_router.put(path="/edit", response_model=AnswerResponse | None)
async def edit(
    condition: AnswerCondition,
    data: AnswerEdit,
    session_factory: async_sessionmaker[AsyncSession] = Depends(get_session_factory),
    this_user: UserDTO = Depends(get_user),
):
    return await AnswerService(session_factory).edit(
        AnswerConditionDTO.model_validate(condition),
        AnswerDTO.model_validate(data),
        this_user,
    )


@answer_router.delete(path="/delete", response_model=bool)
async def delete(
    condition: AnswerCondition,
    session_factory: async_sessionmaker[AsyncSession] = Depends(get_session_factory),
    this_user: UserDTO = Depends(get_user),
):
    return await AnswerService(session_factory).delete(
        AnswerConditionDTO.model_validate(condition), this_user
    )
