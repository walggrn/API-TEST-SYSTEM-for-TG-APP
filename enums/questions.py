from enum import Enum


class QuestionType(Enum):
    """
    Типы вопросов
    """

    CHOICES = "choices"  # варианты
    INPUT = "input"  # ввод ответа
    ORDER = "order"  # правильный порядок
    MATCH = "match"  # найти пары
