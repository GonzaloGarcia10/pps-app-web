from pydantic import BaseModel
from typing import Optional


class Token(BaseModel):
    access_token: str
    token_type: str


class MobileToken(Token):
    """Respuesta de login para clientes móviles (Bearer).

    A diferencia del flujo por cookies (HttpOnly, no accesible desde JS),
    los clientes móviles guardan los tokens en el almacenamiento seguro
    de la app, por eso el refresh token viaja en el cuerpo.
    """

    refresh_token: str


class RefreshTokenRequest(BaseModel):
    """Cuerpo de petición para rotar el refresh token de un cliente móvil."""

    refresh_token: str


class TokenData(BaseModel):
    username: Optional[str] = None
