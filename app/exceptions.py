class NotFoundError(Exception):
    """Resource not found (business-level)."""


class AlreadyExistsError(Exception):
    """Resource conflict / already exists."""


class BusinessError(Exception):
    """Generic business error."""


class UserError(BusinessError):
    """Generic user error."""


class UserNotFoundError(UserError):
    """User not found (business-level)."""


class WrongPasswordError(UserError):
    """Wrong password error."""
