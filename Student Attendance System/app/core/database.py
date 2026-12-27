import sqlite3
from app.core.config import settings


class DatabaseManager:
    def __init__(self, db_name: str = settings.DATABASE_NAME):
        self.db_name = db_name
        self.conn = sqlite3.connect(self.db_name, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON;")
        self._create_tables()

    def _create_tables(self) -> None:
        cursor = self.conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS USERS (
                USER_ID INTEGER PRIMARY KEY AUTOINCREMENT,
                USERNAME VARCHAR(50) UNIQUE NOT NULL,
                PASSWORD_HASH VARCHAR(255) NOT NULL,
                ROLE VARCHAR(20) NOT NULL CHECK (ROLE IN ('admin', 'teacher', 'student', 'parent')),
                LINKED_ID INTEGER,
                CREATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS PARENT (
                PID INTEGER PRIMARY KEY AUTOINCREMENT,
                NAME VARCHAR(100) NOT NULL,
                PHONE VARCHAR(15) UNIQUE NOT NULL,
                EMAIL VARCHAR(100) UNIQUE NOT NULL,
                ADDRESS TEXT NOT NULL,
                RELATIONSHIP VARCHAR(20) NOT NULL
            );
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS TEACHER (
                TID INTEGER PRIMARY KEY AUTOINCREMENT,
                NAME VARCHAR(100) NOT NULL,
                SUBJECT VARCHAR(50) NOT NULL,
                DEPARTMENT VARCHAR(50) NOT NULL,
                PHONE VARCHAR(15) UNIQUE NOT NULL,
                EMAIL VARCHAR(100) UNIQUE NOT NULL,
                isAdmin BOOLEAN DEFAULT 0
            );
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS STUDENT (
                SID INTEGER PRIMARY KEY AUTOINCREMENT,
                NAME VARCHAR(100) NOT NULL,
                EMAIL VARCHAR(100) UNIQUE NOT NULL,
                PID INTEGER NOT NULL,
                CLASS VARCHAR(20) NOT NULL,
                SECTION VARCHAR(10) NOT NULL,
                ROLL_NO VARCHAR(20) UNIQUE NOT NULL,
                FOREIGN KEY (PID) REFERENCES PARENT(PID) ON DELETE CASCADE
            );
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS CLASS (
                CID INTEGER PRIMARY KEY AUTOINCREMENT,
                NAME VARCHAR(50) NOT NULL,
                SECTION VARCHAR(10) NOT NULL,
                TID INTEGER NOT NULL,
                FOREIGN KEY (TID) REFERENCES TEACHER(TID) ON DELETE CASCADE
            );
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS ATTENDANCE (
                AID INTEGER PRIMARY KEY AUTOINCREMENT,
                SID INTEGER NOT NULL,
                TID INTEGER NOT NULL,
                DATE DATE NOT NULL,
                STATUS VARCHAR(10) NOT NULL CHECK (STATUS IN ('Present', 'Absent', 'Late')),
                CLASS_PERIOD INTEGER CHECK (CLASS_PERIOD BETWEEN 1 AND 8),
                FOREIGN KEY (SID) REFERENCES STUDENT(SID) ON DELETE CASCADE,
                FOREIGN KEY (TID) REFERENCES TEACHER(TID) ON DELETE CASCADE
            );
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS NOTIFICATION_LOG (
                NID INTEGER PRIMARY KEY AUTOINCREMENT,
                SID INTEGER NOT NULL,
                PID INTEGER NOT NULL,
                PERCENTAGE REAL NOT NULL,
                MESSAGE TEXT NOT NULL,
                CREATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (SID) REFERENCES STUDENT(SID) ON DELETE CASCADE,
                FOREIGN KEY (PID) REFERENCES PARENT(PID) ON DELETE CASCADE
            );
        """)

        self.conn.commit()


db = DatabaseManager()