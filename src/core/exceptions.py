from typing import Any


class AppException(Exception):
    def __init__(self, message: str, status_code: int = 400):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


class InternalServerException(AppException):
    def __init__(self, message):
        super().__init__(message, 500)


class NotFoundException(AppException):
    def __init__(self, resource: str, id: Any):
        super().__init__(f"{resource} with id {id} not found", 404)


class BadRequestException(AppException):
    def __init__(self, message):
        super().__init__(message, 400)


class UpdateException(InternalServerException):
    def __init__(self, resource: str, id: Any):
        super().__init__(f"Failed to update {resource} with id {id}")


class DeleteException(InternalServerException):
    def __init__(self, resource: str, id: Any):
        super().__init__(f"Failed to delete {resource} with id {id}")
