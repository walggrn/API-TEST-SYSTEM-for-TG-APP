from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from controllers.security.auth import get_user
from controllers.security.has_access import is_active_user
from controllers.deps import get_session_factory
from controllers.schemes.tests import (
    TestResponse,
    TestCreate,
    TestEdit,
    TestCondition,
    TestFilter,
)
from controllers.schemes.base.pagination import PageSetting, PageResponse
from services.tests import TestService
from domain.tests import TestDomain
from domain.test_settings import TestSettingDomain
from domain.questions import BaseQuestionDomain
from domain.question_settings import QuestionSettingDomain
from domain.answers import BaseAnswerDomain
from domain.match_pairs import MatchPairWithAnswersDomain
from domain.users import UserDomain
from dto.tests import TestConditionDTO, TestFilterDTO
from dto.base.page import PageSettingDTO
from enums.questions import QuestionType
from utils.random_key import get_test_key_name
from utils.times import get_actual_timestamp

answer_router = APIRouter(prefix="/tests", dependencies=[Depends(is_active_user)])


@answer_router.get(
    "/",
    response_model=TestResponse,
)
async def get(
    condition: TestCondition,
    session_factory: async_sessionmaker[AsyncSession] = Depends(get_session_factory),
):
    return await TestService(session_factory).get(
        TestConditionDTO.model_validate(condition)
    )


@answer_router.get(path="/page", response_model=PageResponse[TestResponse])
async def list(
    filters: TestFilter,
    allow_topics: bool = False,
    page_setting: PageSetting | None = None,
    session_factory: async_sessionmaker[AsyncSession] = Depends(get_session_factory),
):
    page_setting_dto = (
        PageSettingDTO(**page_setting.model_dump())
        if page_setting is not None
        else PageSettingDTO()
    )
    return await TestService(session_factory).list(
        TestFilterDTO.model_validate(filters), allow_topics, page_setting_dto
    )


@answer_router.post(path="/new", response_model=TestResponse)
async def create(
    data: TestCreate,
    session_factory: async_sessionmaker[AsyncSession] = Depends(get_session_factory),
    this_user: UserDomain = Depends(get_user),
):
    test_key_name = get_test_key_name()
    test = TestDomain(
        key_name=test_key_name,
        created_by=this_user.tg_id,
        created_at=get_actual_timestamp(),
        title=data.title,
        description=data.description,
    )
    test_setting = TestSettingDomain(**data.setting.model_dump())
    answer_create_dict = {
        QuestionType.CHOICES: BaseAnswerDomain.for_choice,
        QuestionType.INPUT: BaseAnswerDomain.for_input,
        QuestionType.ORDER: BaseAnswerDomain.for_order,
    }
    questions_answers_pairs = [
        (
            BaseQuestionDomain(
                test_key_name=test_key_name,
                type=q.type,
                order_in_test=i,
                text=q.text,
            ),
            QuestionSettingDomain(**q.setting.model_dump()),
            (
                None
                if q.answers is None or q.type == QuestionType.MATCH
                else [
                    answer_create_dict[q.type](**ans.model_dump()) for ans in q.answers
                ]
            ),
            (
                None
                if q.match_pairs is None or q.type != QuestionType.MATCH
                else [
                    MatchPairWithAnswersDomain(
                        left_answer=BaseAnswerDomain.for_match(
                            **pair.left_answer.model_dump()
                        ),
                        right_answer=BaseAnswerDomain.for_match(
                            **pair.right_answer.model_dump()
                        ),
                    )
                    for pair in q.match_pairs
                ]
            ),
        )
        for i, q in enumerate(data.questions)
    ]
    return await TestService(session_factory).create(
        test, test_setting, questions_answers_pairs
    )


@answer_router.put(path="/edit", response_model=TestResponse | None)
async def edit(
    condition: TestCondition,
    data: TestEdit,
    session_factory: async_sessionmaker[AsyncSession] = Depends(get_session_factory),
    this_user: UserDomain = Depends(get_user),
):
    return await TestService(session_factory).edit(
        TestConditionDTO.model_validate(condition),
        TestDomain(**data.model_dump()),
        this_user,
    )

@answer_router.patch(path="/hide", response_model=TestResponse | None)
async def hide(
    condition: TestCondition,
    session_factory: async_sessionmaker[AsyncSession] = Depends(get_session_factory),
    this_user: UserDomain = Depends(get_user),
):
    return await TestService(session_factory).

@answer_router.delete(path="/delete", response_model=bool)
async def delete(
    condition: TestCondition,
    session_factory: async_sessionmaker[AsyncSession] = Depends(get_session_factory),
    this_user: UserDomain = Depends(get_user),
):
    return await TestService(session_factory).delete(
        TestConditionDTO.model_validate(condition), this_user
    )
