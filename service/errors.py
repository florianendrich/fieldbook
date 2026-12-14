class ServiceError(Exception):
    """Base exception for service-layer errors."""

    pass


class ValidationError(ServiceError):
    def __init__(self, errors=None, message="Validation failed", status_code=400):
        super().__init__(message)
        self.errors = errors or {}
        self.status_code = status_code


class NotFoundError(ServiceError):
    def __init__(self, message="Not found", status_code=404):
        super().__init__(message)
        self.status_code = status_code


class ConflictError(ServiceError):
    def __init__(self, message="Booking conflicts with an existing booking", conflicts=None):
        super().__init__(message)
        self.conflicts = conflicts or []
