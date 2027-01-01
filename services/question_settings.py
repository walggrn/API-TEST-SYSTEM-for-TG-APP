from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from fastapi import HTTPException, status
from repos.uow.base.uow import SqlAlchemyUnitOfWork
from domain.question_settings import QuestionSettingDomain
from domain.users import UserDomain
from dto.tests import (
    TestConditionDTO,
)
from dto.tests import TestConditionDTO
from dto.questions import QuestionConditionDTO
from dto.question_settings import QuestionSettingConditionDTO


class QuestionSettingService:
    def __init__(self, session_factory: async_sessionmaker[AsyncSession]):
        self._session_factory = session_factory

    async def get(
        self, condition: QuestionSettingConditionDTO, user: UserDomain
    ) -> QuestionSettingDomain | None:
        async with SqlAlchemyUnitOfWork(self._session_factory) as uow:
            q_setting = await uow.question_settings.get(condition)
            if q_setting is not None:
                return q_setting
            return None

    async def edit(
        self,
        condition: QuestionSettingConditionDTO,
        data: QuestionSettingDTO,
        user: UserDTO,
    ) -> QuestionSettingDTO:
        async with SqlAlchemyUnitOfWork(self._session_factory) as uow:
            q_setting = await uow.question_settings.get(
                QuestionSettingConditionDTO.model_validate(condition)
            )
            if q_setting is not None:
                question = await uow.questions.get(
                    QuestionConditionDTO(id=q_setting.question_id)
                )
                test = await uow.tests.get(TestConditionDTO(id=question.test_key_name))
                if test.created_by != user.id:
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail="Не хватет прав доступа.",
                    )
                updated_q_setting = await uow.question_settings.edit(
                    condition,
                    data,
                )
                if updated_q_setting is not None:
                    await uow.commit()
                    return updated_q_setting
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Тест не найден."
            )
