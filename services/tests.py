from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from repos.uow.base.uow import SqlAlchemyUnitOfWork
from services.exceptions.exceptions import NotFoundError, ForbiddenError, ConflictError
from domain.tests import TestDomain
from domain.test_settings import TestSettingDomain
from domain.questions import BaseQuestionDomain
from domain.question_settings import QuestionSettingDomain
from domain.answers import BaseAnswerDomain
from domain.users import UserDomain
from domain.match_pairs import MatchPairWithAnswersDomain, MatchPairDomain
from dto.tests import (
    TestConditionDTO,
    TestFilterDTO,
)
from dto.tests import TestConditionDTO, TestFilterDTO
from dto.base.page import PageDTO, PageSettingDTO
from enums.answers import AnswerMatchSide
from enums.users import UserRole
from utils.times import get_actual_timestamp
from typing import List


class TestService:
    def __init__(self, session_factory: async_sessionmaker[AsyncSession]):
        self._session_factory = session_factory

    async def get(
        self, condition: TestConditionDTO, allow_topics: bool = False
    ) -> TestDomain | None:
        async with SqlAlchemyUnitOfWork(self._session_factory) as uow:
            test = await uow.tests.get(condition)
            if test is not None:
                if allow_topics:
                    topics = await uow.topics.list_by_tests([test.id])
                    test = test.set_topics(topics[test.id])
                return test
            raise NotFoundError()

    async def list(
        self,
        filters: TestFilterDTO,
        allow_topics: bool = False,
        page_setting: PageSettingDTO | None = None,
    ) -> PageDTO[TestDomain] | None:
        async with SqlAlchemyUnitOfWork(self._session_factory) as uow:
            page_tests = await uow.tests.list(
                filters,
                page_setting,
            )
            if allow_topics:
                topics = await uow.topics.list_by_tests(
                    list(map(lambda t: t.id, page_tests.items))
                )
                page_tests.items = list(
                    map(lambda t: t.set_topics(topics[t.id]), page_tests.items)
                )
            return page_tests

    async def create(
        self,
        test: TestDomain,
        setting: TestSettingDomain,
        questions_settings_answers_pairs: List[
            tuple[
                BaseQuestionDomain,
                QuestionSettingDomain,
                List[BaseAnswerDomain] | None,
                List[MatchPairWithAnswersDomain] | None,
            ]
        ],
    ) -> TestDomain:
        async with SqlAlchemyUnitOfWork(self._session_factory) as uow:
            created_test = await uow.tests.add(test)
            await uow.test_settings.add(setting.set_test_id(created_test.id))
            created_questions = await uow.questions.add_many(
                [q for q, _, _, _ in questions_settings_answers_pairs]
            )
            await uow.question_settings.add_many(
                [
                    s.set_question_id(cq.id)
                    for (_, s, _, _), cq in zip(
                        questions_settings_answers_pairs, created_questions
                    )
                ]
            )
            not_match_answers: List[BaseAnswerDomain] = []
            match_answers: List[MatchPairWithAnswersDomain] = []
            for (_, _, a, p), cq in zip(
                questions_settings_answers_pairs, created_questions
            ):
                if a is not None:
                    not_match_answers.extend(ans.set_question_id(cq.id) for ans in a)
                if p is not None:
                    match_answers.extend(
                        MatchPairWithAnswersDomain(
                            question_id=cq.id,
                            left_answer=pair.left_answer.set_question_id(cq.id),
                            right_answer=pair.right_answer.set_question_id(cq.id),
                        )
                        for pair in p
                    )
            if not_match_answers:
                await uow.answers.add_many(not_match_answers)
            if match_answers:
                created_lefts = await uow.answers.add_many(
                    list(map(lambda p: p.left_answer, match_answers))
                )
                created_rights = await uow.answers.add_many(
                    list(map(lambda p: p.right_answer, match_answers))
                )
                pairs_to_save: List[MatchPairDomain] = []
                for ma, created_lefts, created_rights in zip(
                    match_answers, created_lefts, created_rights
                ):
                    pairs_to_save.append(
                        MatchPairDomain(
                            question_id=ma.question_id,
                            left_answer_id=created_lefts.id,
                            right_answer_id=created_rights.id,
                        )
                    )
                await uow.match_pairs.add_many(pairs_to_save)
            await uow.commit()
            return created_test

    async def edit(
        self, condition: TestConditionDTO, data: TestDomain, user: UserDomain
    ) -> TestDomain:
        async with SqlAlchemyUnitOfWork(self._session_factory) as uow:
            test = await uow.tests.get(condition)
            if test is not None:
                if test.created_by != user.id:
                    raise ForbiddenError("это действие доступно только создателю")
                elif test.published_at is not None:
                    raise ForbiddenError("опубликованный тест нельзя изменить")
                updated_test = await uow.tests.edit(
                    condition,
                    data,
                )
                if updated_test is not None:
                    await uow.commit()
                    return updated_test
            raise NotFoundError()

    async def hide(self, condition: TestConditionDTO, user: UserDomain) -> TestDomain:
        async with SqlAlchemyUnitOfWork(self._session_factory) as uow:
            test = await uow.tests.get(condition)
            if test is None:
                raise NotFoundError("тест не найден")
            if test.created_by != user.tg_id:
                raise ForbiddenError("это действие доступно только создателю теста")
            if test.hide_at is not None:
                raise ConflictError("тест уже скрыт")
            test = await uow.tests.edit(
                test.set_new_fields(TestDomain(hide_at=get_actual_timestamp()))
            )
            await uow.commit()
            return test

    async def show(self, condition: TestConditionDTO, user: UserDomain) -> TestDomain:
        async with SqlAlchemyUnitOfWork(self._session_factory) as uow:
            test = await uow.tests.get(condition)
            if test is None:
                raise NotFoundError("тест не найден")
            if test.created_by != user.tg_id:
                raise ForbiddenError("это действие доступно только создателю теста")
            if test.hide_at is None:
                raise ConflictError("тест не скрыт")
            test = await uow.tests.edit(test.set_new_fields(TestDomain(hide_at=None)))
            await uow.commit()
            return test

    async def delete(self, condition: TestConditionDTO, user: UserDomain) -> bool:
        async with SqlAlchemyUnitOfWork(self._session_factory) as uow:
            test = await uow.tests.get(condition)
            if test is not None:
                if not (
                    user.role in (UserRole.MODERATOR, UserRole.ADMIN)
                    or test.created_by == user.id
                ):
                    raise ForbiddenError()
                if not await uow.tests.delete(condition):
                    raise ConflictError()
                await uow.commit()
                return True
            raise NotFoundError()
