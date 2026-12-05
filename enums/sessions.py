import enum


class SessionState(enum.Enum):
    """
    Перечисления стадий прохождения теста
    """

    IN_PROGRESS = "in_progress"  # тест решается
    ABORTED = "aborted"  # время вышло, тест завершен
    COMPLETED = "completed"  # тест завершен


class SessionResult(enum.Enum):
    """
    перечисления результатов сессии
    """

    PASSED = "passed"
    NOT_PASSED = "not_passed"
