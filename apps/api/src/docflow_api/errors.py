from http import HTTPStatus

from fastapi import HTTPException


class ApiError(HTTPException):
    def __init__(
        self,
        status_code: int,
        code: str,
        message: str,
        *,
        stage: str | None = None,
        retryable: bool | None = None,
        user_action: str | None = None,
    ) -> None:
        error = {"code": code, "message": message}
        if stage is not None:
            error.update(
                {"stage": stage, "retryable": retryable, "user_action": user_action}
            )
        super().__init__(
            status_code=status_code,
            detail={"error": error},
        )


def bad_request(code: str, message: str) -> ApiError:
    return ApiError(HTTPStatus.BAD_REQUEST, code, message)


def routing_bad_request(code: str, message: str) -> ApiError:
    return ApiError(
        HTTPStatus.BAD_REQUEST,
        code,
        message,
        stage="routing_failed",
        retryable=False,
        user_action="change_profile",
    )


def not_found(code: str, message: str) -> ApiError:
    return ApiError(HTTPStatus.NOT_FOUND, code, message)


def conflict(code: str, message: str) -> ApiError:
    return ApiError(HTTPStatus.CONFLICT, code, message)
