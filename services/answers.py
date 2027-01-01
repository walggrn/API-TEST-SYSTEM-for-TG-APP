from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from repos.uow.base.uow import SqlAlchemyUnitOfWork, IUnitOfWork
from domain.answers import BaseAnswerDomain
from domain.users import UserDomain
from dto.answers import (
    AnswerConditionDTO,
    AnswerFilterDTO,
)
from dto.questions import QuestionConditionDTO
from dto.base.page import PageDTO, PageSettingDTO
from services.exceptions.exceptions import NotFoundError, ForbiddenError, ConflictError
from enums.users import UserRole


class AnswerService:
    def __init__(self, session_factory: async_sessionmaker[AsyncSession]):
        self._session_factory = session_factory

    async def get(
        self, condition: AnswerConditionDTO, user: UserDomain
    ) -> BaseAnswerDomain:
        async with SqlAlchemyUnitOfWork(self._session_factory) as uow:
            answer = await uow.answers.get(condition)
            if answer is None:
                raise NotFoundError("ответ не найден")
            if user.role not in (UserRole.MODERATOR, UserRole.ADMIN):
                test = await uow.tests.get_by_question_id(answer.question_id)
                if test is None:
                    raise NotFoundError("тест не найден")
                if test.created_by != user.id:
                    last_session = await uow.sessions.get_active_session_test_by_user(
                        user.tg_id, test.key_name
                    )
                    if last_session is None:
                        raise ForbiddenError("не хватает прав доступа")
            return answer

    async def list(
        self,
        filters: AnswerFilterDTO,
        user: UserDomain,
        page_setting: PageSettingDTO | None = None,
    ) -> PageDTO[BaseAnswerDomain]:
        async with SqlAlchemyUnitOfWork(self._session_factory) as uow:
            page_answers = await uow.answers.list(
                filters,
                page_setting,
            )
            if not page_answers.is_empty:
                if user.role not in (UserRole.MODERATOR, UserRole.ADMIN):
                    test = await uow.tests.get_by_question_id(
                        page_answers.items[0].question_id
                    )
                    if test is None:
                        raise NotFoundError("тест не найден")
                    if test.created_by != user.id:
                        last_session = (
                            await uow.sessions.get_active_session_test_by_user(
                                user.tg_id, test.key_name
                            )
                        )
                        if last_session is None:
                            raise ForbiddenError("не хватает прав доступа")
            return page_answers

    async def add(self, data: BaseAnswerDomain, user: UserDomain) -> BaseAnswerDomain:
        async with SqlAlchemyUnitOfWork(self._session_factory) as uow:
            question = await uow.questions.get(
                QuestionConditionDTO(id=data.question_id)
            )
            if question is None:
                raise NotFoundError("вопрос не найден")
            test = await uow.tests.get_by_question_id(question.id)
            if test is None:
                raise NotFoundError("тест не найден")
            if test.created_by != user.id:
                raise ForbiddenError(
                    "это действие может выполнить только создатель теста"
                )
            if test.published_at is not None:
                raise ForbiddenError("невозможно отредактировать опубликованный тест")
            page_answers = await uow.answers.list(
                AnswerFilterDTO(question_id=question.id)
            )
            question = question.set_answers(tuple(page_answers.items))
            if not question.can_add_answers():
                raise ConflictError("вопрос уже имеет максимальное количество ответов")
            answer = await uow.answers.add(data)
            await uow.commit()
            return answer

    async def edit(
        self, condition: AnswerConditionDTO, data: BaseAnswerDomain, user: UserDomain
    ) -> BaseAnswerDomain:
        async with SqlAlchemyUnitOfWork(self._session_factory) as uow:
            answer = await uow.answers.get(condition)
            if answer is None:
                raise NotFoundError("ответ не найден")
            test = await uow.tests.get_by_question_id(answer.question_id)
            if test is None:
                raise NotFoundError("тест не найден")
            if test.created_by != user.id:
                raise ForbiddenError(
                    "это действие может выполнить только создатель теста"
                )
            if test.published_at is not None:
                raise ForbiddenError("невозможно отредактировать опубликованный тест")
            updated_answer = await uow.answers.edit(answer.set_new_fields(data))
            await uow.commit()
            return updated_answer

    async def delete(self, condition: AnswerConditionDTO, user: UserDomain) -> bool:
        async with SqlAlchemyUnitOfWork(self._session_factory) as uow:
            answer = await uow.answers.get(condition)
            if answer is None:
                raise NotFoundError("ответ не найден")
            test = await uow.tests.get_by_question_id(answer.question_id)
            if test is None:
                raise NotFoundError("тест не найден")
            if test.created_by != user.id:
                raise ForbiddenError(
                    "это действие может выполнить только создатель теста"
                )
            if test.published_at is not None:
                raise ForbiddenError("невозможно удалить опубликованный тест")
            res = await uow.answers.delete(condition)
            return res
