from typing import Dict, List, Optional
from app.core.database import DatabaseManager


class UserRepository:
    """Data-access layer for USERS, PARENT, TEACHER, STUDENT, CLASS, ATTENDANCE, and NOTIFICATION_LOG."""

    def __init__(self, db: DatabaseManager):
        self.db = db

    # --- Users ---
    def get_user_by_username(self, username: str) -> Optional[Dict]:
        row = self.db.conn.execute(
            "SELECT USER_ID, USERNAME, PASSWORD_HASH, ROLE, LINKED_ID FROM USERS WHERE USERNAME = ?",
            (username,),
        ).fetchone()
        return dict(row) if row else None

    def create_user(self, username: str, password_hash: str, role: str, linked_id: Optional[int]) -> None:
        self.db.conn.execute(
            "INSERT INTO USERS (USERNAME, PASSWORD_HASH, ROLE, LINKED_ID) VALUES (?, ?, ?, ?)",
            (username, password_hash, role, linked_id),
        )
        self.db.conn.commit()

    def list_users(self) -> List[Dict]:
        rows = self.db.conn.execute(
            "SELECT USER_ID, USERNAME, ROLE, LINKED_ID FROM USERS ORDER BY USER_ID"
        ).fetchall()
        return [dict(r) for r in rows]

    # --- Parents ---
    def create_parent(self, name: str, phone: str, email: str, address: str, relationship: str) -> int:
        cur = self.db.conn.cursor()
        cur.execute(
            "INSERT INTO PARENT (NAME, PHONE, EMAIL, ADDRESS, RELATIONSHIP) VALUES (?, ?, ?, ?, ?)",
            (name, phone, email, address, relationship),
        )
        self.db.conn.commit()
        return cur.lastrowid

    def list_parents(self) -> List[Dict]:
        return [dict(r) for r in self.db.conn.execute("SELECT * FROM PARENT ORDER BY PID").fetchall()]

    def get_parent(self, pid: int) -> Optional[Dict]:
        row = self.db.conn.execute("SELECT * FROM PARENT WHERE PID = ?", (pid,)).fetchone()
        return dict(row) if row else None

    # --- Teachers ---
    def create_teacher(
        self, name: str, subject: str, department: str, phone: str, email: str, is_admin: bool
    ) -> int:
        cur = self.db.conn.cursor()
        cur.execute(
            "INSERT INTO TEACHER (NAME, SUBJECT, DEPARTMENT, PHONE, EMAIL, isAdmin) VALUES (?, ?, ?, ?, ?, ?)",
            (name, subject, department, phone, email, int(is_admin)),
        )
        self.db.conn.commit()
        return cur.lastrowid

    def list_teachers(self) -> List[Dict]:
        return [dict(r) for r in self.db.conn.execute("SELECT * FROM TEACHER ORDER BY TID").fetchall()]

    def get_teacher(self, tid: int) -> Optional[Dict]:
        row = self.db.conn.execute("SELECT * FROM TEACHER WHERE TID = ?", (tid,)).fetchone()
        return dict(row) if row else None

    # --- Students ---
    def create_student(
        self, name: str, email: str, pid: int, student_class: str, section: str, roll_no: str
    ) -> int:
        cur = self.db.conn.cursor()
        cur.execute(
            "INSERT INTO STUDENT (NAME, EMAIL, PID, CLASS, SECTION, ROLL_NO) VALUES (?, ?, ?, ?, ?, ?)",
            (name, email, pid, student_class, section, roll_no),
        )
        self.db.conn.commit()
        return cur.lastrowid

    def list_students(self) -> List[Dict]:
        return [dict(r) for r in self.db.conn.execute("SELECT * FROM STUDENT ORDER BY SID").fetchall()]

    def get_student(self, sid: int) -> Optional[Dict]:
        row = self.db.conn.execute("SELECT * FROM STUDENT WHERE SID = ?", (sid,)).fetchone()
        return dict(row) if row else None

    def get_children_by_parent(self, pid: int) -> List[Dict]:
        rows = self.db.conn.execute("SELECT * FROM STUDENT WHERE PID = ?", (pid,)).fetchall()
        return [dict(r) for r in rows]

    # --- Classes ---
    def create_class(self, name: str, section: str, tid: int) -> int:
        cur = self.db.conn.cursor()
        cur.execute("INSERT INTO CLASS (NAME, SECTION, TID) VALUES (?, ?, ?)", (name, section, tid))
        self.db.conn.commit()
        return cur.lastrowid

    # --- Attendance ---
    def record_attendance(self, sid: int, tid: int, date: str, status: str, class_period: int) -> int:
        cur = self.db.conn.cursor()
        cur.execute(
            "INSERT INTO ATTENDANCE (SID, TID, DATE, STATUS, CLASS_PERIOD) VALUES (?, ?, ?, ?, ?)",
            (sid, tid, date, status, class_period),
        )
        self.db.conn.commit()
        return cur.lastrowid

    def get_attendance_record(self, aid: int) -> Optional[Dict]:
        row = self.db.conn.execute("SELECT * FROM ATTENDANCE WHERE AID = ?", (aid,)).fetchone()
        return dict(row) if row else None

    def update_attendance_status(self, aid: int, new_status: str) -> bool:
        cur = self.db.conn.cursor()
        cur.execute("UPDATE ATTENDANCE SET STATUS = ? WHERE AID = ?", (new_status, aid))
        self.db.conn.commit()
        return cur.rowcount > 0

    def get_student_attendance(self, sid: int) -> List[Dict]:
        rows = self.db.conn.execute(
            """
            SELECT A.AID, A.DATE, A.CLASS_PERIOD, A.STATUS, T.NAME AS teacher_name, T.SUBJECT
            FROM ATTENDANCE A
            JOIN TEACHER T ON A.TID = T.TID
            WHERE A.SID = ?
            ORDER BY A.DATE DESC, A.CLASS_PERIOD ASC
            """,
            (sid,),
        ).fetchall()
        return [dict(r) for r in rows]

    def get_attendance_statuses_for_student(self, sid: int) -> List[str]:
        rows = self.db.conn.execute("SELECT STATUS FROM ATTENDANCE WHERE SID = ?", (sid,)).fetchall()
        return [r["STATUS"] for r in rows]

    def generate_report(
        self,
        by: str = "all",
        date: Optional[str] = None,
        month: Optional[str] = None,
        class_name: Optional[str] = None,
        section: Optional[str] = None,
        sid: Optional[int] = None,
    ) -> List[Dict]:
        query = """
            SELECT A.AID, A.DATE, A.CLASS_PERIOD, A.STATUS,
                   S.SID, S.NAME AS student_name, S.ROLL_NO, S.CLASS, S.SECTION,
                   T.NAME AS teacher_name
            FROM ATTENDANCE A
            JOIN STUDENT S ON A.SID = S.SID
            JOIN TEACHER T ON A.TID = T.TID
            WHERE 1=1
        """
        params: List = []

        if by == "date" and date:
            query += " AND A.DATE = ?"
            params.append(date)
        elif by == "month" and month:
            query += " AND strftime('%Y-%m', A.DATE) = ?"
            params.append(month)
        elif by == "class" and class_name:
            query += " AND S.CLASS = ?"
            params.append(class_name)
            if section:
                query += " AND S.SECTION = ?"
                params.append(section)
        elif by == "student" and sid:
            query += " AND S.SID = ?"
            params.append(sid)

        query += " ORDER BY A.DATE DESC, S.ROLL_NO ASC, A.CLASS_PERIOD ASC"
        return [dict(r) for r in self.db.conn.execute(query, params).fetchall()]

    # --- Notifications ---
    def log_notification(self, sid: int, pid: int, percentage: float, message: str) -> None:
        self.db.conn.execute(
            "INSERT INTO NOTIFICATION_LOG (SID, PID, PERCENTAGE, MESSAGE) VALUES (?, ?, ?, ?)",
            (sid, pid, percentage, message),
        )
        self.db.conn.commit()

    def get_parent_notifications(self, pid: int) -> List[Dict]:
        rows = self.db.conn.execute(
            """
            SELECT N.NID, N.SID, S.NAME AS student_name, N.PERCENTAGE, N.MESSAGE, N.CREATED_AT
            FROM NOTIFICATION_LOG N
            JOIN STUDENT S ON N.SID = S.SID
            WHERE N.PID = ?
            ORDER BY N.CREATED_AT DESC
            """,
            (pid,),
        ).fetchall()
        return [dict(r) for r in rows]

    # --- Dashboard ---
    def get_dashboard_stats(self, today: str) -> Dict:
        return {
            "total_students": self.db.conn.execute("SELECT COUNT(*) AS c FROM STUDENT").fetchone()["c"],
            "total_teachers": self.db.conn.execute("SELECT COUNT(*) AS c FROM TEACHER").fetchone()["c"],
            "total_parents": self.db.conn.execute("SELECT COUNT(*) AS c FROM PARENT").fetchone()["c"],
            "today_entries": self.db.conn.execute(
                "SELECT COUNT(*) AS c FROM ATTENDANCE WHERE DATE = ?", (today,)
            ).fetchone()["c"],
        }