from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Form, HTTPException, Query, Request
from fastapi.responses import HTMLResponse, RedirectResponse

from app.core.config import settings
from app.dependencies.auth import get_current_user, require_user
from app.services.user_service import user_service
from app.utils.helpers import render_page

router = APIRouter()


@router.get("/admin", response_class=HTMLResponse)
def admin_home(request: Request):
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=303)
    if user["role"] != "admin":
        return render_page("Access Denied", "<div class='card'>Only Admins can access this page.</div>", user=user)

    stats = user_service.get_dashboard_stats()
    repo = user_service.repo
    students = repo.list_students()
    teachers = repo.list_teachers()
    parents = repo.list_parents()
    accounts = repo.list_users()

    student_rows = "".join(
        f"<tr><td>{s['SID']}</td><td>{s['ROLL_NO']}</td><td>{s['NAME']}</td><td>{s['CLASS']}-{s['SECTION']}</td><td>{s['PID']}</td></tr>"
        for s in students
    ) or "<tr><td colspan='5'>No students</td></tr>"
    teacher_rows = "".join(
        f"<tr><td>{t['TID']}</td><td>{t['NAME']}</td><td>{t['SUBJECT']}</td><td>{t['DEPARTMENT']}</td><td>{'Yes' if t['isAdmin'] else 'No'}</td></tr>"
        for t in teachers
    ) or "<tr><td colspan='5'>No teachers</td></tr>"
    parent_rows = "".join(
        f"<tr><td>{p['PID']}</td><td>{p['NAME']}</td><td>{p['RELATIONSHIP']}</td><td>{p['PHONE']}</td><td>{p['EMAIL']}</td></tr>"
        for p in parents
    ) or "<tr><td colspan='5'>No parents</td></tr>"
    account_rows = "".join(
        f"<tr><td>{a['USER_ID']}</td><td>{a['USERNAME']}</td><td>{a['ROLE']}</td><td>{a['LINKED_ID']}</td></tr>"
        for a in accounts
    )

    body = f"""
    <div class="card">
        <h2>System Overview (Threshold: {settings.LOW_ATTENDANCE_THRESHOLD}%)</h2>
        <div class="grid">
            <div class="stat"><strong>Students:</strong> {stats['total_students']}</div>
            <div class="stat"><strong>Teachers:</strong> {stats['total_teachers']}</div>
            <div class="stat"><strong>Parents:</strong> {stats['total_parents']}</div>
            <div class="stat"><strong>Today's Entries:</strong> {stats['today_entries']}</div>
        </div>
    </div>
    <div class="card">
        <h3>Create Login Account</h3>
        <form method="post" action="/admin/create-user">
            <input name="username" placeholder="Username" required />
            <input type="password" name="password" placeholder="Password" required />
            <select name="role">
                <option value="admin">admin</option>
                <option value="teacher">teacher</option>
                <option value="student">student</option>
                <option value="parent">parent</option>
            </select>
            <input type="number" name="linked_id" placeholder="Linked TID/SID/PID (optional)" />
            <button type="submit">Create Account</button>
        </form>
    </div>
    <div class="card">
        <h3>Login Accounts</h3>
        <table><tr><th>User ID</th><th>Username</th><th>Role</th><th>Linked ID</th></tr>{account_rows}</table>
        <h3>Students</h3>
        <table><tr><th>SID</th><th>Roll</th><th>Name</th><th>Class-Sec</th><th>PID</th></tr>{student_rows}</table>
        <h3>Teachers</h3>
        <table><tr><th>TID</th><th>Name</th><th>Subject</th><th>Department</th><th>Admin</th></tr>{teacher_rows}</table>
        <h3>Parents</h3>
        <table><tr><th>PID</th><th>Name</th><th>Relationship</th><th>Phone</th><th>Email</th></tr>{parent_rows}</table>
    </div>
    """
    return render_page("Admin Dashboard", body, user=user)


@router.post("/admin/create-user")
def admin_create_user(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    role: str = Form(...),
    linked_id: Optional[str] = Form(None),
):
    require_user(request, ["admin"])
    lid = int(linked_id) if linked_id and linked_id.strip().isdigit() else None
    user_service.ensure_user(username.strip(), password, role, lid)
    return RedirectResponse("/admin", status_code=303)


@router.get("/teacher", response_class=HTMLResponse)
def teacher_portal(request: Request, filter_by: str = Query("all"), filter_val: str = Query("")):
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=303)
    if user["role"] not in ("admin", "teacher"):
        return render_page("Access Denied", "<div class='card'>Only Teachers and Admins can access this page.</div>", user=user)

    repo = user_service.repo
    students = repo.list_students()
    teachers = repo.list_teachers()
    default_tid = user["linked_id"] if (user["role"] == "teacher" and user["linked_id"]) else (teachers[0]["TID"] if teachers else 1)

    if filter_by == "date" and filter_val:
        reports = repo.generate_report(by="date", date=filter_val)
    elif filter_by == "month" and filter_val:
        reports = repo.generate_report(by="month", month=filter_val)
    elif filter_by == "class" and filter_val:
        reports = repo.generate_report(by="class", class_name=filter_val)
    elif filter_by == "student" and filter_val.isdigit():
        reports = repo.generate_report(by="student", sid=int(filter_val))
    else:
        reports = repo.generate_report(by="all")

    student_opts = "".join(
        f"<option value='{s['SID']}'>{s['NAME']} (SID={s['SID']}, {s['CLASS']}-{s['SECTION']})</option>"
        for s in students
    )
    teacher_opts = "".join(
        f"<option value='{t['TID']}' {'selected' if t['TID']==default_tid else ''}>{t['NAME']} (TID={t['TID']})</option>"
        for t in teachers
    )
    report_rows = "".join(
        f"<tr><td>{r['AID']}</td><td>{r['DATE']}</td><td>P{r['CLASS_PERIOD']}</td><td>{r['student_name']}</td>"
        f"<td>{r['CLASS']}-{r['SECTION']}</td><td>{r['STATUS']}</td><td>{r['teacher_name']}</td></tr>"
        for r in reports
    ) or "<tr><td colspan='7'>No attendance records</td></tr>"

    today_str = datetime.now().strftime("%Y-%m-%d")
    body = f"""
    <div class="card">
        <h3>Mark Attendance</h3>
        <form method="post" action="/teacher/mark">
            <select name="tid">{teacher_opts}</select>
            <select name="sid">{student_opts}</select>
            <input type="date" name="date" value="{today_str}" required />
            <select name="status">
                <option value="Present">Present</option>
                <option value="Absent">Absent</option>
                <option value="Late">Late</option>
            </select>
            <input type="number" name="class_period" min="1" max="8" value="1" required />
            <button type="submit">Record Attendance</button>
        </form>
    </div>
    <div class="card">
        <h3>Attendance Reports</h3>
        <form method="get" action="/teacher">
            <select name="filter_by">
                <option value="all">All Records</option>
                <option value="date">By Date (YYYY-MM-DD)</option>
                <option value="month">By Month (YYYY-MM)</option>
                <option value="class">By Class Name</option>
                <option value="student">By Student SID</option>
            </select>
            <input name="filter_val" value="{filter_val}" placeholder="Filter value..." />
            <button type="submit">Filter</button>
        </form>
        <table>
            <tr><th>AID</th><th>Date</th><th>Period</th><th>Student</th><th>Class-Sec</th><th>Status</th><th>Teacher</th></tr>
            {report_rows}
        </table>
    </div>
    """
    return render_page("Teacher Portal", body, user=user)


@router.post("/teacher/mark")
def teacher_mark(
    request: Request,
    tid: int = Form(...),
    sid: int = Form(...),
    date: str = Form(...),
    status: str = Form(...),
    class_period: int = Form(...),
):
    require_user(request, ["admin", "teacher"])
    user_service.mark_attendance(sid, tid, date, status, class_period)
    return RedirectResponse("/teacher", status_code=303)


@router.get("/student", response_class=HTMLResponse)
def student_portal(request: Request, sid: Optional[int] = Query(None)):
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=303)
    if user["role"] not in ("admin", "student"):
        return render_page("Access Denied", "<div class='card'>Only Students and Admins can access this page.</div>", user=user)

    repo = user_service.repo
    students = repo.list_students()
    target_sid = user.get("linked_id") if user["role"] == "student" else (sid or (students[0]["SID"] if students else None))

    details_html = "<p>No student record linked to this account.</p>"
    if target_sid:
        s_row = repo.get_student(target_sid)
        if s_row:
            pct = user_service.get_attendance_percentage(target_sid)
            recs = repo.get_student_attendance(target_sid)
            rows_html = "".join(
                f"<tr><td>{r['DATE']}</td><td>P{r['CLASS_PERIOD']}</td><td>{r['SUBJECT']}</td><td>{r['teacher_name']}</td><td>{r['STATUS']}</td></tr>"
                for r in recs
            ) or "<tr><td colspan='5'>No records yet</td></tr>"
            alert_html = (
                f"<div class='alert'>Low Attendance Warning: {pct}% is below {settings.LOW_ATTENDANCE_THRESHOLD}%.</div>"
                if pct < settings.LOW_ATTENDANCE_THRESHOLD else ""
            )
            details_html = f"""
                <h3>{s_row['NAME']} ({s_row['CLASS']}-{s_row['SECTION']}, Roll: {s_row['ROLL_NO']})</h3>
                <p><strong>Attendance Percentage:</strong> {pct}%</p>
                {alert_html}
                <table><tr><th>Date</th><th>Period</th><th>Subject</th><th>Teacher</th><th>Status</th></tr>{rows_html}</table>
            """
    return render_page("Student Portal", f"<div class='card'>{details_html}</div>", user=user)


@router.get("/parent", response_class=HTMLResponse)
def parent_portal(request: Request, pid: Optional[int] = Query(None)):
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=303)
    if user["role"] not in ("admin", "parent"):
        return render_page("Access Denied", "<div class='card'>Only Parents and Admins can access this page.</div>", user=user)

    repo = user_service.repo
    parents = repo.list_parents()
    target_pid = user.get("linked_id") if user["role"] == "parent" else (pid or (parents[0]["PID"] if parents else None))

    content_html = "<p>No parent profile linked to this account.</p>"
    if target_pid:
        p_row = repo.get_parent(target_pid)
        if p_row:
            children = repo.get_children_by_parent(target_pid)
            notifs = repo.get_parent_notifications(target_pid)
            child_blocks = ""
            for ch in children:
                pct = user_service.get_attendance_percentage(ch["SID"])
                recs = repo.get_student_attendance(ch["SID"])
                rec_rows = "".join(
                    f"<tr><td>{r['DATE']}</td><td>P{r['CLASS_PERIOD']}</td><td>{r['SUBJECT']}</td><td>{r['STATUS']}</td></tr>"
                    for r in recs
                ) or "<tr><td colspan='4'>No records</td></tr>"
                child_blocks += f"<h4>{ch['NAME']} — {pct}%</h4><table><tr><th>Date</th><th>Period</th><th>Subject</th><th>Status</th></tr>{rec_rows}</table>"
            notif_html = "".join(
                f"<div class='alert'><strong>[{n['CREATED_AT']}]</strong> {n['MESSAGE']}</div>"
                for n in notifs
            ) or "<p>No low-attendance alerts.</p>"
            content_html = f"<h3>Parent: {p_row['NAME']}</h3><h4>Notifications</h4>{notif_html}<h4>Children</h4>{child_blocks}"

    return render_page("Parent Portal", f"<div class='card'>{content_html}</div>", user=user)


@router.post("/api/attendance")
def api_mark_attendance(
    request: Request,
    sid: int = Form(...),
    tid: int = Form(...),
    date: str = Form(...),
    status: str = Form(...),
    class_period: int = Form(...),
):
    require_user(request, ["admin", "teacher"])
    try:
        aid = user_service.mark_attendance(sid, tid, date, status, class_period)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return {"AID": aid, "message": "Attendance recorded"}


@router.get("/api/students/{sid}/attendance")
def api_student_attendance(request: Request, sid: int):
    user = require_user(request, ["admin", "teacher", "student"])
    if user["role"] == "student" and user.get("linked_id") != sid:
        raise HTTPException(status_code=403, detail="Students can only view their own attendance.")
    student = user_service.repo.get_student(sid)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return {
        "student": student,
        "percentage": user_service.get_attendance_percentage(sid),
        "records": user_service.repo.get_student_attendance(sid),
    }