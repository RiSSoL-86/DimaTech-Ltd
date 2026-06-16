import enum


class Role(str, enum.Enum):
    """User roles for RBAC."""

    USER = "user"
    ADMIN = "admin"
