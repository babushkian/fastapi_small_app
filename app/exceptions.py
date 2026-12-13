class NotFoundError(Exception):
    """Resource not found (business-level)."""


class AlreadyExistsError(Exception):
    """Resource conflict / already exists."""


class CSRFError(Exception):
    """CSRF error."""

class BusinessError(Exception):
    """Generic business error."""


class UserError(BusinessError):
    """Generic user error."""


class AuthenticationError(BusinessError):
    """Generic authentication error."""

