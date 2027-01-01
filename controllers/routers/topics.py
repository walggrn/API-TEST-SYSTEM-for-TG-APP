from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from controllers.security.has_access import is_active_user, require_role
from enums.users import UserRole
from controllers.deps import get_session_factory
from controllers.schemes.topics import (
    TopicResponse,
    TopicCreate,
    TopicEdit,
    TopicCondition,
    TopicFilter,
)
from controllers.schemes.base.pagination import PageSetting, PageResponse
from domain.topics import TopicDomain
from dto.topics import TopicPatchDTO, TopicConditionDTO, TopicFilterDTO
from dto.base.page import PageSettingDTO
from repos.uow.base.uow import SqlAlchemyUnitOfWork

topic_router = APIRouter(prefix="/topics", dependencies=[Depends(is_active_user)])


@topic_router.get(
    "/",
    response_model=TopicResponse,
)
async def get(
    condition: TopicCondition,
    session_factory: async_sessionmaker[AsyncSession] = Depends(get_session_factory),
):
    async with SqlAlchemyUnitOfWork(session_factory) as uow:
        topic = await uow.topics.get(TopicConditionDTO.model_validate(condition))
        if topic is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Тема не найдена."
            )
        return TopicResponse.model_validate(topic)


@topic_router.get(path="/page", response_model=PageResponse[TopicResponse])
async def list(
    filters: TopicFilter,
    page_setting: PageSetting | None,
    session_factory: async_sessionmaker[AsyncSession] = Depends(get_session_factory),
):
    page = (
        PageSettingDTO()
        if page_setting is None
        else PageSettingDTO(
            number_page=page_setting.number_page, size_per_page=page_setting.size
        )
    )
    async with SqlAlchemyUnitOfWork(session_factory) as uow:
        page_topics = await uow.topics.list(
            TopicFilterDTO.model_validate(filters), page
        )
        return PageResponse(
            items=[TopicResponse.model_validate(e) for e in page_topics.items],
            number_page=page_topics.number_page,
            size_per_page=page_topics.size_per_page,
            total_items=page_topics.total_items,
            total_pages=page_topics.total_pages,
            has_prev=page_topics.has_prev,
            has_next=page_topics.has_next,
        )


@topic_router.post(
    path="/new",
    response_model=TopicResponse,
    dependencies=[Depends(require_role(UserRole.MODERATOR, UserRole.ADMIN))],
)
async def create(
    data: TopicCreate,
    session_factory: async_sessionmaker[AsyncSession] = Depends(get_session_factory),
):
    async with SqlAlchemyUnitOfWork(session_factory) as uow:
        created_t = await uow.topics.add(TopicDomain(name=data.name))
        await uow.commit()
        return TopicResponse.model_validate(created_t)


@topic_router.patch(
    path="/edit",
    response_model=TopicResponse,
    dependencies=[Depends(require_role(UserRole.MODERATOR, UserRole.ADMIN))],
)
async def edit(
    condition: TopicCondition,
    data: TopicEdit,
    session_factory: async_sessionmaker[AsyncSession] = Depends(get_session_factory),
):
    async with SqlAlchemyUnitOfWork(session_factory) as uow:
        topic = await uow.topics.get(TopicConditionDTO.model_validate(condition))
        if topic is None:
            raise RuntimeError()
        edited_t = topic.set_edited_fields(
            TopicPatchDTO.model_validate(data).model_dump(exclude_none=True)
        )
        await uow.topics.edit(edited_t)
        await uow.commit()
        return TopicResponse.model_validate(edited_t)


@topic_router.delete(
    path="/delete",
    response_model=bool,
    dependencies=[Depends(require_role(UserRole.MODERATOR, UserRole.ADMIN))],
)
async def delete(
    condition: TopicCondition,
    session_factory: async_sessionmaker[AsyncSession] = Depends(get_session_factory),
):
    async with SqlAlchemyUnitOfWork(session_factory) as uow:
        st = await uow.topics.delete(TopicConditionDTO.model_validate(condition))
        await uow.commit()
        return st
