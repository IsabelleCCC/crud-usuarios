from .base import AppBaseModel


class UserToken(AppBaseModel):
    access_token: str
    refresh_token: str


class TokenPayload(AppBaseModel):
    exp: int = None
    email: str = None
    name: str = None
    id: int = None
