from dataclasses import dataclass, replace
from domain.base.base import BaseDomain
from domain.exceptions.exceptions import (
    WrongFieldFormatError,
    RuntimeError,
    ConflictError,
)
from domain.answers import AnswerDomain
from domain.match_pairs import MatchPairDomain
from enums.questions import QuestionType


@dataclass(frozen=True, kw_only=True)
class QuestionDomain(BaseDomain):
    id: int | None = None
    test_key_name: str | None = None
    type: QuestionType | None = None
    order_in_test: int | None = None
    text: str | None = None

    answers_loaded: bool = False
    answers: tuple[AnswerDomain, ...] = ()
    match_pairs_loaded: bool = False
    match_pairs: tuple[MatchPairDomain, ...] = ()
    

    def __post_init__(self):
        pass

    def set_test_id(self, test_id: int):
        if test_id < 0:
            raise WrongFieldFormatError()
        return replace(self, test_id=test_id)

    def set_answers(self, answers: tuple[AnswerDomain, ...]):
        return replace(self, answers_loaded=True, answers=answers)

    def set_match_pairs(self, match_pairs: tuple[MatchPairDomain]):
        return replace(self, match_pairs_loaded=True, match_pairs=match_pairs)

    def can_add_answers(self) -> bool:
        if not self.answers_loaded:
            raise RuntimeError("ответы не загружены")
        if self.type == QuestionType.CHOICES:
            if len(self.answers) > 10:
                return False
        elif self.type == QuestionType.INPUT:
            if len(self.answers) == 1:
                return False
        elif self.type == QuestionType.ORDER:
            if len(self.answers) > 10:
                return False
        else:
            if len(self.answers) > 20:
                return False
        return True

    def validate_with_answers(self):
        if not self.answers_loaded:
            raise RuntimeError()
        else:
            if len(self.answers) == 0:
                raise ConflictError("вопрос без ответов")
            if len(self.answers) != len(set(map(lambda ans: ans.id, self.answers))):
                raise ConflictError("присутствуют дубликаты ответов")
            if any(ans.question_id != self.id for ans in self.answers):
                raise ConflictError("ответы не относятся к вопросу")
        if self.type == QuestionType.CHOICES:
            self._validate_question_choice_type()
        elif self.type == QuestionType.INPUT:
            self._validate_question_input_type()
        elif self.type == QuestionType.ORDER:
            self._validate_question_order_type()
        elif self.type == QuestionType.MATCH:
            self._validate_question_match_type()

    def _validate_question_choice_type(self):
        if not (2 <= len(self.answers) <= 10):
            raise ConflictError(
                "для вопроса с вариантами ответов ответов количество ответов должно быть от 2 до 10 включительно"
            )
        if not (
            0 < sum(1 for ans in self.answers if ans.is_correct) < len(self.answers)
        ):
            raise ConflictError(
                "для вопроса с выбором вариантов ответа необходимо один и более верных вариантов ответа, но не все"
            )
        checked_display_order = set()
        for ans in self.answers:
            checked_display_order.add(ans.display_order)
        if len(checked_display_order) != len(self.answers):
            raise ConflictError(
                "порядок отображения неккоректен, есть повторяющийся порядок у нескольких ответов"
            )

    def _validate_question_input_type(self):
        if len(self.answers) != 1:
            raise ConflictError(
                "для вопроса с вводом текста не может быть несколько правильных вариантов ответа"
            )

    def _validate_question_order_type(self):
        count_answers = len(self.answers)
        if not (2 <= count_answers <= 10):
            raise ConflictError(
                "для вопроса с порядком ответов количество ответов должно быть от 2 до 10 включительно"
            )
        checked_display_order = set()
        checked_correct_order = set()
        for ans in self.answers:
            checked_display_order.add(ans.display_order)
            checked_correct_order.add(ans.correct_order)
        if len(checked_display_order) != len(self.answers):
            raise ConflictError(
                "порядок отображения неккоректен, есть повторяющийся порядок у нескольких ответов"
            )
        if checked_correct_order != {i for i in range(0, len(self.answers))}:
            raise ConflictError(
                "правильный порядок для каждого ответа должен быть в [0...N-1], где N - количество ответов в вопросе, а так же не повторятся"
            )

    def _validate_question_match_type(self):
        if not self.match_pairs_loaded:
            raise RuntimeError("пары не загружены")
        count_answers = len(self.answers)
        if not (count_answers % 2 == 0 and 4 <= count_answers <= 20):
            raise ConflictError(
                "для вопроса с сопоставлением пар количество ответов должно быть от 4(2 пары) до 20(10 пар) включительно"
            )
        if len(self.match_pairs) * 2 != count_answers:
            raise ConflictError("количество пар не соответствует количеству ответов")
        answers_by_ids: dict[int, AnswerDomain] = {
            ans.id: ans for ans in self.answers if ans.id is not None
        }
        checked_ans_ids = set()
        for pair in self.match_pairs:
            left_answer = answers_by_ids.get(pair.left_answer_id)
            if left_answer is None:
                raise ConflictError("отсутствует левая часть пары")
            if left_answer.id in checked_ans_ids:
                raise ConflictError("повторяющееся левая часть пары")
            checked_ans_ids.add(left_answer.id)
            right_answer = answers_by_ids.get(pair.right_answer_id)
            if right_answer is None:
                raise ConflictError("отсутствует правая часть пары")
            if right_answer.id in checked_ans_ids:
                raise ConflictError("повторяющееся правая часть пары")
            checked_ans_ids.add(right_answer.id)
