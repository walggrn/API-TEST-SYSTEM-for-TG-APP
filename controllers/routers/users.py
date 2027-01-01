from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from services.users import UserService
from controllers.security.auth import get_user
from controllers.security.has_access import is_active_user
from controllers.security.has_access import require_role
from enums.users import UserRole
from repos.uow.base.uow import SqlAlchemyUnitOfWork
from controllers.deps import get_session_factory

from controllers.schemes.users import UserResponse, UserPatch, UserCondition, UserFilter
from controllers.schemes.base.pagination import PageSetting, PageResponse

from dto.users import UserConditionDTO, UserFilterDTO
from dto.base.page import PageSettingDTO

user_router = APIRouter(prefix="/users", dependencies=[Depends(is_active_user)])


@user_router.get(
    "/",
    response_model=UserResponse,
    dependencies=[Depends(require_role(UserRole.ADMIN, UserRole.MODERATOR))],
)
async def get(
    condition: UserCondition,
    session_factory: async_sessionmaker[AsyncSession] = Depends(get_session_factory),
):
    async with SqlAlchemyUnitOfWork(session_factory) as uow:
        user = await uow.users.get(UserConditionDTO.model_validate(condition))
    return UserResponse.model_validate(user)


@user_router.get(
    "/list",
    response_model=PageResponse[UserResponse],
    dependencies=[Depends(require_role(UserRole.ADMIN, UserRole.MODERATOR))],
)
async def list(
    filters: UserFilter,
    page_setting: PageSetting,
    session_factory: async_sessionmaker[AsyncSession] = Depends(get_session_factory),
):
    async with SqlAlchemyUnitOfWork(session_factory) as uow:
        users = await uow.users.list(
            UserFilterDTO.model_validate(filters),
            PageSettingDTO(
                number_page=page_setting.number_page, size_per_page=page_setting.size
            ),
        )
    return PageResponse(
        items=[UserResponse.model_validate(item) for item in users.items],
        number_page=users.number_page,
        size_per_page=users.size_per_page,
        total_items=users.total_items,
        total_pages=users.total_pages,
        has_prev=users.has_prev,
        has_next=users.has_next,
    )


@user_router.patch(
    path="/new-role",
    response_model=UserResponse,
    dependencies=[Depends(require_role(UserRole.ADMIN))],
)
async def set_new_role(
    payload: UserPatch,
    session_factory: async_sessionmaker[AsyncSession] = Depends(get_session_factory),
):
    return await UserService(session_factory).set_new_role(payload.tg_id, payload.role)


@user_router.patch(
    path="/block",
    response_model=UserResponse,
    dependencies=[Depends(require_role(UserRole.ADMIN))],
)
async def block_user(
    tg_id: int,
    session_factory: async_sessionmaker[AsyncSession] = Depends(get_session_factory),
    this_user: UserResponse = Depends(get_user),
):
    if this_user.tg_id == tg_id:
        raise HTTPException(status_code=status.HTTP_405_METHOD_NOT_ALLOWED, detail="")
    return await UserService(session_factory).block_user(tg_id)


@user_router.patch(
    path="/unblock",
    response_model=UserResponse,
    dependencies=[Depends(require_role(UserRole.ADMIN))],
)
async def unblock_user(
    tg_id: int,
    session_factory: async_sessionmaker[AsyncSession] = Depends(get_session_factory),
    this_user: UserResponse = Depends(get_user),
):
    if this_user.tg_id == tg_id:
        raise HTTPException(status_code=status.HTTP_405_METHOD_NOT_ALLOWED, detail="")
    return await UserService(session_factory).block_user(tg_id)
