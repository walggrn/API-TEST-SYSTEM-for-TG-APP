import enum


class SessionState(enum.Enum):
    """
    Перечисления стадий прохождения теста
    """

    IN_PROGRESS = "in_progress"  # тест решается
    ABORTED = "aborted"  # время вышло, тест завершен
    FINISHED = "finished"  # тест завершен


class SessionResult(enum.Enum):
    """
    перечисления результатов сессии
    """

    PASSED = "passed"  # тест пройден
    NOT_PASSED = "not_passed"  # тест не пройден
    NO_THRESHOLD = "no_threshold"  # тест не имеет порога для прохождения
