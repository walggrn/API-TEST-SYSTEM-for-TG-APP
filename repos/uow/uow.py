from abc import ABC
from typing import Self
from sqlalchemy.ext.asyncio import async_sessionmaker, AsyncSession
from functools import cached_property
from repos.answers import AnswerRepository
from repos.match_pairs import MatchPairRepository
from repos.question_settings import QuestionSettingRepository
from repos.questions import QuestionRepository
from repos.sessions import SessionRepository
from repos.test_settings import TestSettingRepository
from repos.tests import TestRepository
from repos.topics import TopicRepository
from repos.session_answers import (
    UserChoiceAnswerRepository,
    UserInputAnswerRepository,
    UserOrderAnswerRepository,
    UserMatchAnswerRepository,
)
from repos.users import UserRepository


class IUnitOfWork(ABC):
    answers: AnswerRepository
    match_pairs: MatchPairRepository
    question_settings: QuestionSettingRepository
    questions: QuestionRepository
    sessions: SessionRepository
    test_settings: TestSettingRepository
    tests: TestRepository
    topics: TopicRepository
    user_choice_answers: UserChoiceAnswerRepository
    user_input_answers: UserInputAnswerRepository
    user_order_answers: UserOrderAnswerRepository
    user_match_answers: UserMatchAnswerRepository
    users: UserRepository

    async def __aenter__(self) -> Self: ...

    async def __aexit__(self, exc_type, exc, tb) -> None: ...

    async def commit(self) -> None: ...

    async def rollback(self) -> None: ...


class SqlAlchemyUnitOfWork(IUnitOfWork):
    def __init__(self, session_factory: async_sessionmaker[AsyncSession]) -> None:
        self._factory = session_factory

    async def __aenter__(self) -> Self:
        self._session: AsyncSession = self._factory()
        return self

    async def __aexit__(self, exc_type, exc, tb) -> None:
        try:
            if exc_type is not None:
                await self._session.rollback()
        finally:
            await self._session.close()

    async def commit(self) -> None:
        await self._session.commit()

    async def rollback(self) -> None:
        await self._session.rollback()

    @cached_property
    def answers(self) -> AnswerRepository:
        return AnswerRepository(self._session)

    @cached_property
    def answers_match_pairs(self) -> MatchPairRepository:
        return MatchPairRepository(self._session)

    @cached_property
    def question_settings(self) -> QuestionSettingRepository:
        return QuestionSettingRepository(self._session)

    @cached_property
    def questions(self) -> QuestionRepository:
        return QuestionRepository(self._session)

    @cached_property
    def sessions(self) -> SessionRepository:
        return SessionRepository(self._session)

    @cached_property
    def test_settings(self) -> TestSettingRepository:
        return TestSettingRepository(self._session)

    @cached_property
    def tests(self) -> TestRepository:
        return TestRepository(self._session)

    @cached_property
    def topics(self) -> TopicRepository:
        return TopicRepository(self._session)

    @cached_property
    def user_choice_answers(self) -> UserChoiceAnswerRepository:
        return UserChoiceAnswerRepository(self._session)

    @cached_property
    def user_input_answers(self) -> UserInputAnswerRepository:
        return UserInputAnswerRepository(self._session)

    @cached_property
    def user_order_answers(self) -> UserOrderAnswerRepository:
        return UserOrderAnswerRepository(self._session)

    @cached_property
    def user_match_answers(self) -> UserMatchAnswerRepository:
        return UserMatchAnswerRepository(self._session)

    @cached_property
    def users(self) -> UserRepository:
        return UserRepository(self._session)
