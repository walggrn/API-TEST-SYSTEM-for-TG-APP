from fastapi import Header, HTTPException, status, Depends
from sqlalchemy.ext.asyncio import async_sessionmaker, AsyncSession
from telegram_init_data import validate, parse, InitData
from telegram_init_data.exceptions import (
    SignatureMissingError,
    AuthDateInvalidError,
    ExpiredError,
    SignatureInvalidError,
)
from config import BOT_TOKEN
from controllers.deps import get_session_factory
from domain.users import UserDomain
from dto.users import UserPatchDTO, UserConditionDTO
from repos.uow.base.uow import SqlAlchemyUnitOfWork as sql_uow


async def verify_init_data(
    init_data: str = Header(..., alias="X-Telegram-Init-Data")
) -> InitData:
    try:
        validate(init_data, BOT_TOKEN)
        return parse(init_data)
    except (
        SignatureMissingError,
        AuthDateInvalidError,
        ExpiredError,
        SignatureInvalidError,
    ) as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e))


async def get_tg_user_data(
    init_data: InitData = Depends(verify_init_data),
) -> dict:
    user_data = init_data.get("user")
    if user_data is not None:
        return {
            "tg_id": user_data.get("id"),
            "tg_username": user_data.get("username"),
            "tg_first_name": user_data.get("first_name"),
            "tg_last_name": user_data.get("last_name"),
        }
    else:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="")


async def get_user(
    tg_user_data: dict = Depends(get_tg_user_data),
    session_factory: async_sessionmaker[AsyncSession] = Depends(get_session_factory),
) -> UserDomain:
    tg_id = tg_user_data.get("tg_id")
    if tg_id is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="")
    async with sql_uow(session_factory) as uow:
        user = await uow.users.get(UserConditionDTO(tg_id=tg_id))
        if user is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="")
        return user
