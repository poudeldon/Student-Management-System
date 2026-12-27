from typing import Dict, Optional


def role_home_path(role: str) -> str:
    return {
        "admin": "/admin",
        "teacher": "/teacher",
        "student": "/student",
        "parent": "/parent",
    }.get(role, "/login")


def render_page(
    title: str,
    body: str,
    user: Optional[Dict] = None,
    error: Optional[str] = None,
) -> str:
    role = user["role"] if user else None
    nav_links = []
    if role == "admin":
        nav_links.append('<a href="/admin">Admin Dashboard</a>')
    if role in ("admin", "teacher"):
        nav_links.append('<a href="/teacher">Teacher Portal</a>')
    if role in ("admin", "student"):
        nav_links.append('<a href="/student">Student Portal</a>')
    if role in ("admin", "parent"):
        nav_links.append('<a href="/parent">Parent Portal</a>')
    if user:
        nav_links.append('<a href="/docs">API Docs</a>')
        nav_links.append(
            f'<span style="color:#bfdbfe; margin-left:12px;">{user["username"]} ({role})</span>'
        )
        nav_links.append('<a href="/logout" style="margin-left:12px; color:#fca5a5;">Logout</a>')
    else:
        nav_links.append('<a href="/login">Login</a>')

    error_box = f'<div class="alert">{error}</div>' if error else ""

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8" />
        <title>{title}</title>
        <style>
            body {{ font-family: Arial, sans-serif; max-width: 1000px; margin: 24px auto; padding: 0 16px; background: #f7f9fc; color: #222; }}
            nav {{ background: #1e3a8a; padding: 12px 16px; border-radius: 8px; margin-bottom: 20px; }}
            nav a {{ color: #fff; text-decoration: none; margin-right: 16px; font-weight: bold; }}
            nav a:hover {{ text-decoration: underline; }}
            .card {{ background: #fff; padding: 16px; border-radius: 8px; box-shadow: 0 1px 4px rgba(0,0,0,0.08); margin-bottom: 18px; }}
            .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 12px; }}
            .stat {{ background: #eff6ff; padding: 12px; border-radius: 6px; border-left: 4px solid #1e3a8a; }}
            table {{ width: 100%; border-collapse: collapse; margin-top: 10px; }}
            th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; font-size: 14px; }}
            th {{ background: #f1f5f9; }}
            input, select, button {{ padding: 7px 10px; margin: 4px 4px 4px 0; border-radius: 4px; border: 1px solid #ccc; }}
            button {{ background: #1e3a8a; color: #fff; border: none; cursor: pointer; }}
            button:hover {{ background: #172554; }}
            .alert {{ background: #fef2f2; border-left: 4px solid #dc2626; padding: 10px; margin: 8px 0; border-radius: 4px; color: #991b1b; }}
            .hint {{ background: #f1f5f9; padding: 10px; border-radius: 6px; font-size: 13px; margin-top: 12px; }}
        </style>
    </head>
    <body>
        <nav>{"".join(nav_links)}</nav>
        <h1>{title}</h1>
        {error_box}
        {body}
    </body>
    </html>
    """