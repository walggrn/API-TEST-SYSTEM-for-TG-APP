from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from repos.uow.uow import SqlAlchemyUnitOfWork
from domain.sessions import SessionDomain
from domain.users import UserDomain
from services.exceptions.exceptions import NotFoundError, ForbiddenError, ConflictError
from dto.sessions import SessionConditionDTO, SessionFilterDTO
from dto.tests import TestConditionDTO
from dto.base.page import PageDTO, PageSettingDTO
from enums.sessions import SessionState
from enums.users import UserRole
from utils.times import get_actual_timestamp


class SessionService:
    def __init__(self, session_factory: async_sessionmaker[AsyncSession]):
        self._session_factory = session_factory

    async def get(
        self, condition: SessionConditionDTO, user: UserDomain
    ) -> SessionDomain | None:
        async with SqlAlchemyUnitOfWork(self._session_factory) as uow:
            session = await uow.sessions.get(condition)
            if session is not None:
                if user.tg_id != session.user_tg_id and user.role not in (
                    UserRole.MODERATOR,
                    UserRole.ADMIN,
                ):
                    raise ForbiddenError("не хватает прав доступа")
                if session.state is SessionState.COMPLETED:
                    return session
                else:
                    if (
                        session.state == SessionState.IN_PROGRESS
                        and session.expires_at is not None
                        and session.expires_at <= get_actual_timestamp()
                    ):
                        updated_session = await uow.sessions.edit(
                            condition,
                            session.set_new_state(SessionState.ABORTED),
                        )
                        if updated_session is not None:
                            await uow.commit()
                            return updated_session
                        else:
                            raise ConflictError()
                    return session
            return None

    async def list(
        self,
        filters: SessionFilterDTO,
        user: UserDomain,
        page_setting: PageSettingDTO | None = None,
    ) -> PageDTO[SessionDomain]:
        async with SqlAlchemyUnitOfWork(self._session_factory) as uow:
            if user.role in (UserRole.MODERATOR, UserRole.ADMIN) or (
                filters.user_tg_id is not None and user.tg_id == filters.user_tg_id
            ):
                page_sessions = await uow.sessions.list(
                    filters,
                    page_setting,
                )
            else:
                raise ForbiddenError("не хватает прав доступа")
            return page_sessions

    async def add(self, session: SessionDomain, user: UserDomain) -> SessionDomain:
        async with SqlAlchemyUnitOfWork(self._session_factory) as uow:
            test = await uow.tests.get(TestConditionDTO(key_name=session.test_key_name))
            if test is None:
                raise NotFoundError("тест не найден")
            if test.published_at is None:
                raise ForbiddenError("тест не опубликован")
            active_session = await uow.sessions.get_active_session_test_by_user(
                user_tg_id=user.tg_id, test_key_name=session.test_key_name
            )
            if active_session is not None:
                raise ForbiddenError("нельзя одновременно проходить один тест")
            question_id = await uow.questions.get_first_question_id_by_test_id(
                session.test_key_name
            )
            created_session = await uow.sessions.add(
                session.set_other_question_id(question_id)
            )
            await uow.commit()
            return created_session

    async def delete(self, condition: SessionConditionDTO, user: UserDomain) -> bool:
        async with SqlAlchemyUnitOfWork(self._session_factory) as uow:
            session = await uow.sessions.get(condition)
            if session is None:
                raise NotFoundError("сессия не найдена")
            if session.user_tg_id != user.tg_id:
                raise ForbiddenError("только создатель сессии может выполнить удаление")
            res = await uow.sessions.delete(condition)
            if res:
                await uow.commit()
            return res
