from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from controllers.security.auth import verify_init_data, get_tg_user_data
from controllers.deps import get_session_factory
from service.users import UserService
from controllers.schemes.users import UserResponse

auth_router = APIRouter(prefix="/auth", dependencies=[Depends(verify_init_data)])


@auth_router.post("/register", response_model=UserResponse)
async def register_user(
    session_factory: async_sessionmaker[AsyncSession] = Depends(get_session_factory),
    tg_user_data: dict = Depends(get_tg_user_data),
):
    created_user = await UserService(session_factory).register(tg_user_data)
    return UserResponse.model_validate(created_user)
