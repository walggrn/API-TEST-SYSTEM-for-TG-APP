from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from service.questions import QuestionService
from controllers.security.auth import get_user
from controllers.security.has_access import is_active_user
from controllers.deps import get_session_factory
from controllers.schemes.questions import (
    QuestionResponse,
    QuestionWithAnswersResponse,
    QuestionCreate,
    QuestionEdit,
    QuestionCondition,
    QuestionFilter,
)
from controllers.schemes.answers import AnswerResponse
from controllers.schemes.base.pagination import PageSetting, PageResponse
from dto.questions import (
    QuestionDTO,
    QuestionConditionDTO,
    QuestionFilterDTO,
)
from dto.users import UserDTO
from dto.base.page import PageSettingDTO

question_router = APIRouter(prefix="/questions", dependencies=[Depends(is_active_user)])


@question_router.get(
    "/",
    response_model=QuestionResponse | None,
)
async def get(
    condition: QuestionCondition,
    session_factory: async_sessionmaker[AsyncSession] = Depends(get_session_factory),
    this_user: UserDTO = Depends(get_user),
):
    return await QuestionService(session_factory).get(
        QuestionConditionDTO.model_validate(condition), this_user
    )


@question_router.get(
    "/with-answers",
    response_model=QuestionWithAnswersResponse | None,
)
async def get_with_answers(
    condition: QuestionCondition,
    session_factory: async_sessionmaker[AsyncSession] = Depends(get_session_factory),
    this_user: UserDTO = Depends(get_user),
):
    question_w_answers = await QuestionService(session_factory).get_with_answers(
        QuestionConditionDTO.model_validate(condition), this_user
    )
    if question_w_answers is not None:
        return (
            QuestionWithAnswersResponse(
                id=question_w_answers.id,
                test_key_name=question_w_answers.test_id,
                type=question_w_answers.type,
                text=question_w_answers.text,
                answers=[
                    AnswerResponse.model_validate(answer)
                    for answer in question_w_answers.answers
                ],
            )
            if question_w_answers is not None
            else None
        )
    return None


@question_router.get(path="/page", response_model=PageResponse[QuestionResponse])
async def list(
    filters: QuestionFilter,
    page_setting: PageSetting,
    session_factory: async_sessionmaker[AsyncSession] = Depends(get_session_factory),
    this_user: UserDTO = Depends(get_user),
):
    page = (
        PageSettingDTO()
        if page_setting is None
        else PageSettingDTO(
            number_page=page_setting.number_page, size_per_page=page_setting.size
        )
    )
    question_page = await QuestionService(session_factory).list(
        QuestionFilterDTO.model_validate(filters), page, this_user
    )
    if question_page is not None:
        return PageResponse(
            items=[
                QuestionResponse.model_validate(item) for item in question_page.items
            ],
            number_page=question_page.number_page,
            size_per_page=question_page.size_per_page,
            total_items=question_page.total_items,
            total_pages=question_page.total_pages,
            has_prev=question_page.has_prev,
            has_next=question_page.has_next,
        )
    return None


@question_router.post(path="/new", response_model=QuestionResponse)
async def create(
    data: QuestionCreate,
    session_factory: async_sessionmaker[AsyncSession] = Depends(get_session_factory),
    this_user: UserDTO = Depends(get_user),
):
    question = await QuestionService(session_factory).create(
        QuestionDTO.model_validate(data), this_user
    )
    return QuestionResponse.model_validate(question)


@question_router.put(path="/edit", response_model=QuestionResponse | None)
async def edit(
    condition: QuestionCondition,
    data: QuestionEdit,
    session_factory: async_sessionmaker[AsyncSession] = Depends(get_session_factory),
    this_user: UserDTO = Depends(get_user),
):
    question = await QuestionService(session_factory).edit(
        QuestionConditionDTO.model_validate(condition),
        QuestionDTO.model_validate(data),
        this_user,
    )
    return QuestionResponse.model_validate(question)


@question_router.delete(path="/delete", response_model=bool)
async def delete(
    condition: QuestionCondition,
    session_factory: async_sessionmaker[AsyncSession] = Depends(get_session_factory),
    this_user: UserDTO = Depends(get_user),
):
    return await QuestionService(session_factory).delete(
        QuestionConditionDTO.model_validate(condition), this_user
    )
