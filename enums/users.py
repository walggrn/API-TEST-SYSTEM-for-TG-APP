import enum


class UserRole(enum.Enum):
    """
    Перечисления ролей пользователей
    """

    COMMON_USER = "common"
    MODERATOR = "moderator"
    ADMIN = "admin"
