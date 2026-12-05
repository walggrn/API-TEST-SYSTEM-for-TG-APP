from fastapi import Depends, HTTPException, status
from typing import Callable
from enums.users import UserRole
from domain.users import UserDomain
from controllers.security.auth import get_user


def is_active_user() -> Callable:
    async def check_user_status(user: UserDomain = Depends(get_user)) -> None:
        if user.is_blocked:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Пользователь заблокирован.",
            )

    return Depends(check_user_status)


def require_role(*roles: UserRole) -> Callable:
    allowed = set(roles)

    async def check_user_role(user: UserDomain = Depends(get_user)) -> None:
        if user.role not in allowed:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Роль пользователя не разрешает выполнить это действие.",
            )

    return Depends(check_user_role)
