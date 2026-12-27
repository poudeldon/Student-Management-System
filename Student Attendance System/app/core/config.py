import os


class Settings:
    PROJECT_NAME: str = os.getenv("PROJECT_NAME", "Student Attendance Management System")
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = os.getenv("ATTENDANCE_SECRET_KEY", "change-this-secret-in-production-2026")
    SESSION_COOKIE: str = os.getenv("SESSION_COOKIE", "sams_session")
    DATABASE_NAME: str = os.getenv("DATABASE_NAME", "student_attendance.db")
    LOW_ATTENDANCE_THRESHOLD: float = float(os.getenv("LOW_ATTENDANCE_THRESHOLD", "75.0"))


settings = Settings()