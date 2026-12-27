from typing import Optional
from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse

from app.core.config import settings
from app.core.security import create_session_token
from app.dependencies.auth import get_current_user, require_user
from app.services.user_service import user_service
from app.utils.helpers import render_page, role_home_path

router = APIRouter()


@router.get("/", response_class=HTMLResponse)
def root(request: Request):
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=303)
    return RedirectResponse(role_home_path(user["role"]), status_code=303)


@router.get("/login", response_class=HTMLResponse)
def login_page(request: Request, error: Optional[str] = None):
    user = get_current_user(request)
    if user:
        return RedirectResponse(role_home_path(user["role"]), status_code=303)

    body = """
    <div class="card">
        <h3>Sign In</h3>
        <form method="post" action="/login">
            <div><input name="username" placeholder="Username" required /></div>
            <div><input type="password" name="password" placeholder="Password" required /></div>
            <div><button type="submit">Login</button></div>
        </form>
        <div class="hint">
            <strong>Demo Credentials:</strong><br/>
            Admin: <code>admin</code> / <code>admin123</code><br/>
            Teacher: <code>teacher1</code> / <code>teacher123</code><br/>
            Student: <code>student1</code> / <code>student123</code><br/>
            Parent: <code>parent1</code> / <code>parent123</code>
        </div>
    </div>
    """
    return render_page("System Login", body, error=error)


@router.post("/login")
def login_submit(username: str = Form(...), password: str = Form(...)):
    session_data = user_service.authenticate(username, password)
    if not session_data:
        return RedirectResponse("/login?error=Invalid+username+or+password", status_code=303)

    token = create_session_token(session_data)
    response = RedirectResponse(role_home_path(session_data["role"]), status_code=303)
    response.set_cookie(key=settings.SESSION_COOKIE, value=token, httponly=True, samesite="lax")
    return response


@router.get("/logout")
def logout():
    response = RedirectResponse("/login", status_code=303)
    response.delete_cookie(settings.SESSION_COOKIE)
    return response


@router.get("/api/me")
def api_me(request: Request):
    return require_user(request)