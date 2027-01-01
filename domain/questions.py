from dataclasses import dataclass, replace
from typing import Self
from domain.base.base import BaseDomain
from domain.question_settings import QuestionSettingDomain
from domain.answers import (
    ChoiceAnswerDomain,
    InputAnswerDomain,
    OrderAnswerDomain,
    MatchAnswerDomain,
)
from domain.match_pairs import MatchPairDomain
from domain.exceptions.exceptions import IDExistsButObjectNotCreated
from enums.questions import QuestionType
from enums.answers import AnswerMatchSide


@dataclass(frozen=True, kw_only=True)
class BaseQuestionDomain(BaseDomain):
    id: int | None = None
    test_key_name: str
    order_in_test: int
    text: str

    question_setting: QuestionSettingDomain

    def __post_init__(self):
        if self.id is not None:
            self._validate_int_field("id", self.id, 0)
        if self.test_key_name is not None:
            self._validate_string_field("test_key_name", self.test_key_name, 16, 16)
        self._validate_int_field("order_in_test", self.order_in_test, 0)
        self._validate_string_field("text", self.text, 0, 256)

    def ready_to_publish(self):
        raise NotImplementedError()

    def validate_to_add_model(self) -> None:
        if self.id is not None:
            raise IDExistsButObjectNotCreated()


@dataclass(frozen=True, kw_only=True)
class ChoiceQuestionDomain(BaseQuestionDomain):
    type: QuestionType = QuestionType.CHOICES
    answers: tuple[ChoiceAnswerDomain, ...] = ()

    def ready_to_publish(self):
        count_answers = 0
        count_correct_answers = 0
        d_orders = set()
        for ans in self.answers:
            count_answers += 1
            if type(ans) is not ChoiceAnswerDomain:
                raise
            if ans.id is None:
                raise
            if ans.question_id != self.id:
                raise
            if not 0 <= ans.display_order <= len(self.answers) - 1:
                raise
            if ans.display_order in d_orders:
                raise
            d_orders.add(ans.display_order)
            count_correct_answers += 1 if ans.is_correct else 0
        if not 2 <= count_answers <= 10:
            raise
        if not 1 <= count_correct_answers <= len(self.answers) - 1:
            raise


@dataclass(frozen=True, kw_only=True)
class InputQuestionDomain(BaseQuestionDomain):
    type: QuestionType = QuestionType.INPUT
    answers: tuple[InputAnswerDomain, ...] = ()

    def ready_to_publish(self):
        if len(self.answers) != 1:
            raise
        answer = self.answers[0]
        if type(answer) is not InputAnswerDomain:
            raise
        if answer.id is None:
            raise
        if answer.question_id != self.id:
            raise


@dataclass(frozen=True, kw_only=True)
class OrderQuestionDomain(BaseQuestionDomain):
    type: QuestionType = QuestionType.ORDER
    answers: tuple[OrderAnswerDomain, ...] = ()

    def ready_to_publish(self):
        if not 2 <= len(self.answers) <= 10:
            raise
        d_orders = set()
        c_orders = set()
        for ans in self.answers:
            if type(ans) is not OrderAnswerDomain:
                raise
            if ans.id is None:
                raise
            if ans.question_id != self.id:
                raise
            if ans.display_order in d_orders:
                raise
            d_orders.add(ans.display_order)
            if ans.correct_order in c_orders:
                raise
            c_orders.add(ans.correct_order)


@dataclass(frozen=True, kw_only=True)
class MatchQuestionDomain(BaseQuestionDomain):
    type: QuestionType = QuestionType.MATCH
    answers: tuple[MatchAnswerDomain, ...] = ()
    match_pairs: tuple[MatchPairDomain, ...] = ()

    def ready_to_publish(self):
        if not 4 <= len(self.answers) <= 20:
            raise
        if len(self.match_pairs) * 2 != len(self.answers):
            raise
        pairs = dict(
            map(
                lambda pair: (pair.left_answer_id, pair.right_answer_id),
                self.match_pairs,
            )
        )
        if len(pairs) != len(self.match_pairs):
            raise
        if len({pair.right_answer_id for pair in self.match_pairs}) != len(
            self.match_pairs
        ):
            raise
        answers_by_id = dict(map(lambda ans: (ans.id, ans), self.answers))
        for left_ans_id, right_ans_id in pairs.items():
            left_answer = answers_by_id.get(left_ans_id)
            right_answer = answers_by_id.get(right_ans_id)
            if left_answer is None or right_answer is None:
                raise
            if (
                type(left_answer) is not MatchAnswerDomain
                or type(right_answer) is not MatchAnswerDomain
            ):
                raise
            if left_answer.side != AnswerMatchSide.LEFT:
                raise
            if right_answer.side != AnswerMatchSide.RIGHT:
                raise
