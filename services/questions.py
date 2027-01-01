from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from fastapi import HTTPException, status
from repos.uow.base.uow import SqlAlchemyUnitOfWork, IUnitOfWork
from services.exceptions.exceptions import NotFoundError, ForbiddenError, ConflictError
from domain.questions import BaseQuestionDomain
from domain.question_settings import QuestionSettingDomain
from domain.answers import BaseAnswerDomain
from domain.match_pairs import MatchPairWithAnswersDomain, MatchPairDomain
from domain.users import UserDomain
from dto.questions import (
    QuestionConditionDTO,
    QuestionFilterDTO,
)
from dto.answers import AnswerFilterDTO
from dto.tests import TestConditionDTO
from dto.base.page import PageDTO, PageSettingDTO
from enums.users import UserRole
from enums.answers import AnswerMatchSide
from typing import List


class QuestionService:
    def __init__(self, session_factory: async_sessionmaker[AsyncSession]):
        self._session_factory = session_factory

    async def get(
        self,
        condition: QuestionConditionDTO,
        user: UserDomain,
        get_with_answers: bool = False,
    ) -> BaseQuestionDomain:
        async with SqlAlchemyUnitOfWork(self._session_factory) as uow:
            question = await uow.questions.get(condition)
            if question is not None:
                if user.role not in (UserRole.MODERATOR, UserRole.ADMIN):
                    try:
                        await self._have_access(uow, question, user)
                    except Exception as e:
                        pass
                if get_with_answers:
                    answers = await uow.answers.list(
                        AnswerFilterDTO(question_id=question.id)
                    )
                    question = question.set_answers(tuple(answers.items))
                return question
            raise NotFoundError()

    async def list(
        self,
        filters: QuestionFilterDTO,
        user: UserDomain,
        page_setting: PageSettingDTO | None = None,
    ) -> PageDTO[BaseQuestionDomain]:
        async with SqlAlchemyUnitOfWork(self._session_factory) as uow:
            page_questions = await uow.questions.list(
                filters,
                page_setting,
            )
            if not page_questions.is_empty:
                if user.role not in (UserRole.MODERATOR, UserRole.ADMIN):
                    await self._have_access(uow, page_questions.items[0], user)
            return page_questions

    async def add(
        self,
        question: BaseQuestionDomain,
        q_setting: QuestionSettingDomain,
        answers: List[BaseAnswerDomain] | None,
        match_pairs: List[MatchPairWithAnswersDomain] | None,
        user: UserDomain,
    ) -> BaseQuestionDomain:
        async with SqlAlchemyUnitOfWork(self._session_factory) as uow:
            test = await uow.tests.get(TestConditionDTO(id=question.id))
            if test is None:
                raise NotFoundError()
            if test.created_by != user.id:
                raise ForbiddenError()
            created_question = await uow.questions.add(question)
            await uow.question_settings.add(
                q_setting.set_question_id(created_question.id)
            )
            if match_pairs is None and answers is not None:
                await uow.answers.add_many(
                    [ans.set_question_id(created_question.id) for ans in answers]
                )
            elif answers is None and match_pairs is not None:
                left_answers: List[BaseAnswerDomain] = []
                right_answers: List[BaseAnswerDomain] = []
                for p_ans in match_pairs:
                    left_a, right_a = p_ans.left_answer, p_ans.right_answer
                    left_answers.append(
                        BaseAnswerDomain.for_match(
                            question_id=created_question.id,
                            content_type=left_a.content_type,
                            side=AnswerMatchSide.LEFT,
                            content=left_a.content,
                            display_order=left_a.display_order,
                        )
                    )
                    right_answers.append(
                        BaseAnswerDomain.for_match(
                            question_id=created_question.id,
                            content_type=right_a.content_type,
                            side=AnswerMatchSide.RIGHT,
                            content=right_a.content,
                            display_order=right_a.display_order,
                        )
                    )
                await uow.answers.add_many(left_answers)
                await uow.answers.add_many(right_answers)
                pairs_to_save = list(
                    map(
                        lambda pair: MatchPairDomain(
                            question_id=created_question.id,
                            left_answer_id=pair[0].id,
                            right_answer_id=pair[1].id,
                        ),
                        zip(left_answers, right_answers),
                    )
                )
                await uow.match_pairs.add_many(pairs_to_save)
            await uow.commit()
            return created_question

    async def edit(
        self,
        condition: QuestionConditionDTO,
        data: BaseQuestionDomain,
        user: UserDomain,
    ) -> BaseQuestionDomain | None:
        async with SqlAlchemyUnitOfWork(self._session_factory) as uow:
            question = await uow.questions.get(condition)
            if question is not None:
                await self._have_access(uow, question, user)
                updated_question = await uow.questions.edit(
                    condition,
                    data,
                )
                await uow.commit()
                return updated_question
            raise NotFoundError()

    async def delete(self, condition: QuestionConditionDTO, user: UserDomain) -> bool:
        async with SqlAlchemyUnitOfWork(self._session_factory) as uow:
            question = await uow.questions.get(condition)
            if question is not None:
                await self._have_access(uow, question, user)
                if not await uow.questions.delete(
                    QuestionConditionDTO.model_validate(condition)
                ):
                    raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="")
                await uow.commit()
                return True
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Вопрос не найден."
            )

    async def _have_access(
        self, uow: IUnitOfWork, question: BaseQuestionDomain, user: UserDomain
    ) -> None:
        test = await uow.tests.get(TestConditionDTO(id=question.test_key_name))
        if test is None:
            raise NotFoundError()
        if test.published_at is not None:
            raise ConflictError()
        if test.created_by != user.id:
            raise ForbiddenError()
