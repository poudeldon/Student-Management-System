from typing import Literal, Optional
from pydantic import BaseModel, Field

RoleType = Literal["admin", "teacher", "student", "parent"]
StatusType = Literal["Present", "Absent", "Late"]


class LoginRequest(BaseModel):
    username: str
    password: str


class UserCreate(BaseModel):
    username: str
    password: str
    role: RoleType
    linked_id: Optional[int] = None


class ParentCreate(BaseModel):
    name: str
    phone: str
    email: str
    address: str
    relationship: str


class TeacherCreate(BaseModel):
    name: str
    subject: str
    department: str
    phone: str
    email: str
    is_admin: bool = False


class StudentCreate(BaseModel):
    name: str
    email: str
    pid: int
    student_class: str
    section: str
    roll_no: str


class AttendanceCreate(BaseModel):
    sid: int
    tid: int
    date: str
    status: StatusType
    class_period: int = Field(..., ge=1, le=8)


class AttendanceUpdate(BaseModel):
    tid: int
    new_status: StatusType