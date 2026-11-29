class DatabaseError(Exception):
    """Raised when a database operation fails."""


class ConflictError(DatabaseError):
    """Raised when a database constraint is violated."""


class ValidationError(Exception):
    """Raised when input validation fails."""


class NotFoundError(Exception):
    """Raised when a requested resource does not exist."""