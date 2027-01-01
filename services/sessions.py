from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from repos.uow.base.uow import SqlAlchemyUnitOfWork
from domain.sessions import SessionDomain
from domain.users import UserDomain
from services.exceptions.exceptions import NotFoundError, ForbiddenError, ConflictError
from dto.sessions import SessionConditionDTO, SessionFilterDTO
from dto.tests import TestConditionDTO
from dto.questions import QuestionFilterDTO
from dto.base.page import PageDTO, PageSettingDTO
from enums.sessions import SessionState
from enums.users import UserRole
from utils.times import get_actual_timestamp
from random import shuffle


class SessionService:
    def __init__(self, session_factory: async_sessionmaker[AsyncSession]):
        self._session_factory = session_factory

    async def get(
        self, condition: SessionConditionDTO, user: UserDomain
    ) -> SessionDomain | None:
        async with SqlAlchemyUnitOfWork(self._session_factory) as uow:
            session = await uow.sessions.get(condition)
            if session is None:
                return None
            if user.tg_id != session.user_tg_id and user.role not in (
                UserRole.MODERATOR,
                UserRole.ADMIN,
            ):
                raise ForbiddenError("не хватает прав доступа")
            if session.state is SessionState.FINISHED:
                return session
            else:
                if (
                    session.state == SessionState.IN_PROGRESS
                    and session.expires_at is not None
                    and session.expires_at <= get_actual_timestamp()
                ):
                    updated_session = await uow.sessions.edit(
                        session.abort(get_actual_timestamp())
                    )
                    if updated_session is not None:
                        await uow.commit()
                        return updated_session
                    raise ConflictError()
                return session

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

    async def add(self, test_key_name: str, user: UserDomain) -> SessionDomain:
        async with SqlAlchemyUnitOfWork(self._session_factory) as uow:
            test = await uow.tests.get(TestConditionDTO(key_name=test_key_name))
            if test is None:
                raise NotFoundError("тест не найден")
            if test.published_at is None:
                raise ForbiddenError("тест не опубликован")

            active_session = await uow.sessions.get_active_session_test_by_user(
                user_tg_id=user.tg_id, test_key_name=test_key_name
            )
            if active_session is not None:
                raise ForbiddenError("нельзя одновременно проходить один тест")

            questions_per_test = await uow.questions.list(
                QuestionFilterDTO(test_key_name=test.key_name)
            )
            question_ids = list(map(lambda id: id.id, questions_per_test.items))
            if not test.setting.fixed_question_positions:
                shuffle(question_ids)  # меняем порядок вопросов для прохождения

            session = SessionDomain(
                user_tg_id=user.tg_id,
                test_key_name=test_key_name,
                question_ids=tuple(question_ids),
                started_at=get_actual_timestamp(),
            )
            session.validate_to_create()
            created_session = await uow.sessions.add(session)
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
