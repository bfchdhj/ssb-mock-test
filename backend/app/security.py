import hmac

from fastapi import Header, HTTPException

from .config import ADMIN_TOKEN


def require_admin(x_admin_token: str | None = Header(default=None)) -> None:
    if not x_admin_token or not hmac.compare_digest(x_admin_token.encode(), ADMIN_TOKEN.encode()):
        raise HTTPException(status_code=401, detail="Admin token missing or invalid")
