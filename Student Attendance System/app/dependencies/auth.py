from typing import Dict, List, Optional
from fastapi import HTTPException, Request

from app.core.config import settings
from app.core.security import parse_session_token


def get_current_user(request: Request) -> Optional[Dict]:
    return parse_session_token(request.cookies.get(settings.SESSION_COOKIE))


def require_user(request: Request, allowed_roles: Optional[List[str]] = None) -> Dict:
    user = get_current_user(request)
    if not user:
        raise HTTPException(status_code=401, detail="Not authenticated. Please log in at /login.")
    if allowed_roles and user["role"] not in allowed_roles:
        raise HTTPException(
            status_code=403,
            detail=f"Forbidden: role '{user['role']}' does not have access to this resource.",
        )
    return user