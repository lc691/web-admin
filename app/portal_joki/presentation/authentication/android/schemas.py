"""
Android Authentication Schemas.

Request schemas untuk autentikasi Android.
"""

from pydantic import BaseModel


class AndroidLoginRequest(BaseModel):
    """Request body untuk Android login."""

    username: str
    password: str
    csrf_token: str
    remember: bool = False
