from fastapi import Request
from fastapi.responses import JSONResponse
from domain.exceptions.exceptions import EmptyFieldError, ValidationError, WrongFieldFormatError

""" исключения для доменных моделей """


async def empty_field_error_handler(request: Request, exc: EmptyFieldError):
    pass


async def validation_error_handler(request: Request, exc: ValidationError):
    return JSONResponse(status_code=422, content={"detail": str(exc)})


async def wrong_field_format_error_handler(
    request: Request, exc: WrongFieldFormatError
):
    pass


# async def forbidden_error_handler(request: Request, exc: ForbiddenError):
#    return JSONResponse(status_code=403, content={"detail": str(exc)})
