class DomainException(Exception): ...


class EmptyFieldError(DomainException):
    """поле пустое"""

    pass


class WrongFieldFormatError(DomainException):
    """неккоректный формат поля"""

    pass


class StartsWithSpaceError(DomainException):
    """текстовое поле начинается с пробела"""

    pass


class EndsWithSpaceError(DomainException):
    """текстовое поле заканчивается пробелом"""

    pass


class HaveSpaceError(DomainException):
    """текстовое поле обладает"""


class ConflictError(DomainException):
    """универсальная ошибка"""

    pass


class EditFieldError(DomainException):
    """ошибка изменения значения поля"""

    pass


class IDExistsButObjectNotCreated(DomainException):
    """у объекта задан ID, но объект не создан"""

    pass


class RuntimeError(DomainException):
    """ошибка в коде"""

    pass
