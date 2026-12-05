class ServiceError(Exception): ...


class NotFoundError(ServiceError):
    """Сущность не найдена"""

    pass


class ForbiddenError(ServiceError):
    """Не хватает прав доступа"""

    pass


class ConflictError(ServiceError):
    """Общая ошибка"""

    pass
