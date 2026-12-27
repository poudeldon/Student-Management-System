from datetime import datetime
from typing import Dict, List, Optional

from app.core.config import settings
from app.core.database import db
from app.core.security import hash_password, verify_password
from app.repositories.user_repository import UserRepository

VALID_STATUSES = ("Present", "Absent", "Late")


class UserService:
    def __init__(self, repo: UserRepository):
        self.repo = repo

    def ensure_user(self, username: str, password: str, role: str, linked_id: Optional[int]) -> None:
        if not self.repo.get_user_by_username(username):
            self.repo.create_user(username, hash_password(password), role, linked_id)

    def authenticate(self, username: str, password: str) -> Optional[Dict]:
        user = self.repo.get_user_by_username(username.strip())
        if not user or not verify_password(password, user["PASSWORD_HASH"]):
            return None
        return {
            "user_id": user["USER_ID"],
            "username": user["USERNAME"],
            "role": user["ROLE"],
            "linked_id": user["LINKED_ID"],
        }

    def get_attendance_percentage(self, sid: int) -> float:
        statuses = self.repo.get_attendance_statuses_for_student(sid)
        if not statuses:
            return 100.0
        weighted = sum(
            1.0 if s == "Present" else (0.5 if s == "Late" else 0.0) for s in statuses
        )
        return round((weighted / len(statuses)) * 100.0, 2)

    def _check_and_notify(self, sid: int) -> None:
        student = self.repo.get_student(sid)
        if not student:
            return
        pct = self.get_attendance_percentage(sid)
        if pct < settings.LOW_ATTENDANCE_THRESHOLD:
            msg = (
                f"ALERT: {student['NAME']} (Roll: {student['ROLL_NO']}) "
                f"attendance is {pct}%, below the {settings.LOW_ATTENDANCE_THRESHOLD}% threshold."
            )
            self.repo.log_notification(sid, student["PID"], pct, msg)

    def mark_attendance(self, sid: int, tid: int, date: str, status: str, class_period: int) -> int:
        if status not in VALID_STATUSES:
            raise ValueError(f"Invalid status '{status}'.")
        if not (1 <= class_period <= 8):
            raise ValueError("class_period must be between 1 and 8.")
        if not self.repo.get_teacher(tid):
            raise LookupError("Teacher not found.")
        aid = self.repo.record_attendance(sid, tid, date, status, class_period)
        self._check_and_notify(sid)
        return aid

    def update_attendance(self, aid: int, new_status: str) -> bool:
        if new_status not in VALID_STATUSES:
            raise ValueError(f"Invalid status '{new_status}'.")
        rec = self.repo.get_attendance_record(aid)
        if not rec:
            return False
        updated = self.repo.update_attendance_status(aid, new_status)
        if updated:
            self._check_and_notify(rec["SID"])
        return updated

    def get_dashboard_stats(self) -> Dict:
        return self.repo.get_dashboard_stats(datetime.now().strftime("%Y-%m-%d"))

    def seed_demo_data(self) -> None:
        self.ensure_user("admin", "admin123", "admin", None)
        if len(self.repo.list_teachers()) > 0:
            return

        pid = self.repo.create_parent(
            "Ram Prasad Sharma", "9841000001", "ram.sharma@example.com", "Kathmandu", "Father"
        )
        tid = self.repo.create_teacher(
            "Santosh Pajiyar", "System Analysis & Design", "CSIT", "9841000002", "santosh@example.com", True
        )
        self.repo.create_class("BSc.CSIT", "A", tid)
        sid1 = self.repo.create_student("Aarav Sharma", "aarav@example.com", pid, "BSc.CSIT", "A", "01")
        sid2 = self.repo.create_student("Sita Thapa", "sita@example.com", pid, "BSc.CSIT", "A", "02")

        self.ensure_user("teacher1", "teacher123", "teacher", tid)
        self.ensure_user("student1", "student123", "student", sid1)
        self.ensure_user("student2", "student123", "student", sid2)
        self.ensure_user("parent1", "parent123", "parent", pid)

        self.mark_attendance(sid1, tid, "2026-12-25", "Present", 1)
        self.mark_attendance(sid1, tid, "2026-12-26", "Absent", 1)
        self.mark_attendance(sid2, tid, "2026-12-25", "Present", 1)


user_service = UserService(UserRepository(db))