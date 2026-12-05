from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from sqlalchemy.exc import IntegrityError
from domain.users import UserDomain
from dto.users import UserConditionDTO
from repos.uow.uow import SqlAlchemyUnitOfWork
from services.exceptions.exceptions import NotFoundError, ForbiddenError, ConflictError
from enums.users import UserRole


class UserService:
    def __init__(self, session_factory: async_sessionmaker[AsyncSession]):
        self._session_factory = session_factory

    async def register(self, tg_user_data: dict) -> UserDomain:
        new_user = UserDomain(**tg_user_data)
        async with SqlAlchemyUnitOfWork(self._session_factory) as uow:
            user = await uow.users.get(UserConditionDTO(tg_id=new_user.tg_id))
            if user is not None:
                raise ForbiddenError()
            try:
                created_user = await uow.users.add(new_user)
                await uow.commit()
                return created_user
            except IntegrityError as e:
                await uow.rollback()
                raise ConflictError()

    async def set_new_role(self, tg_id: int, role: UserRole) -> UserDomain:
        async with SqlAlchemyUnitOfWork(self._session_factory) as uow:
            user = await uow.users.get(UserConditionDTO(tg_id=tg_id))
            if user is None:
                raise NotFoundError()
            if user.id is not None:
                updated_user = await uow.users.edit(
                    UserConditionDTO(id=user.id), user.set_new_role(role)
                )
                if updated_user is not None:
                    await uow.commit()
                    return updated_user
            raise ConflictError()

    async def block_user(self, tg_id: int) -> UserDomain:
        async with SqlAlchemyUnitOfWork(self._session_factory) as uow:
            user = await uow.users.get(UserConditionDTO(id=None, tg_id=tg_id))
            if user is None:
                raise NotFoundError()
            if user.id is not None:
                updated_user = await uow.users.edit(
                    UserConditionDTO(id=user.id), user.block()
                )
                if updated_user is not None:
                    await uow.commit()
                    return updated_user
            raise ConflictError()

    async def unblock_user(self, tg_id: int) -> UserDomain:
        async with SqlAlchemyUnitOfWork(self._session_factory) as uow:
            user = await uow.users.get(UserConditionDTO(id=None, tg_id=tg_id))
            if user is None:
                raise NotFoundError()
            if user.id is not None:
                updated_user = await uow.users.edit(
                    UserConditionDTO(id=user.id, tg_id=None), user.unblock()
                )
                if updated_user is not None:
                    await uow.commit()
                    return updated_user
            raise ValueError("")
