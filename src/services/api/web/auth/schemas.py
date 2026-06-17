from pydantic import EmailStr, Field

from services.api.common.schemas import CamelCaseModel


class SignUpRequest(CamelCaseModel):
    """Payload accepted by the signup endpoints."""

    email: EmailStr
    password: str = Field(min_length=8)


class SignInRequest(CamelCaseModel):
    """Credentials accepted by the signin endpoint."""

    email: EmailStr
    password: str


class RefreshTokenRequest(CamelCaseModel):
    """A refresh token, used to rotate a pair or to log out."""

    refresh_token: str


class TokenResponse(CamelCaseModel):
    """Issued access token together with its refresh token."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"
