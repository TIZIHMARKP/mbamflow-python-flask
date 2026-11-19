
class AppError(Exception):
    status_code = 400
    code = "bad_request"

    def __init__(self, message: str, status_code: int = 400, code: str = None):
        super().__init__(message)

        self.message = message
        self.status_code = status_code

        if code:
            self.code = code

class ConflictError(AppError):
    status_code = 409
    code = "conflict"

class NotFoundError(AppError):
    status_code = 404
    code = "not_found"

class ExternalServiceError(AppError):
    status_code = 502
    code = "external_service_error"

class InsufficientFundsError(AppError):
    status_code = 400
    code = "insufficient_funds"