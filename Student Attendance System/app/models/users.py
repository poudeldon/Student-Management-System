from dataclasses import dataclass
from typing import Optional


@dataclass
class User:
    user_id: int
    username: str
    password_hash: str
    role: str
    linked_id: Optional[int] = None


@dataclass
class Parent:
    PID: int
    name: str
    phone: str
    email: str
    address: str
    relationship: str


@dataclass
class Teacher:
    TID: int
    name: str
    subject: str
    department: str
    phone: str
    email: str
    isAdmin: bool = False


@dataclass
class Student:
    SID: int
    name: str
    email: str
    PID: int
    student_class: str
    section: str
    rollNo: str


@dataclass
class ClassRoom:
    CID: int
    name: str
    section: str
    TID: int


@dataclass
class Attendance:
    studentId: int
    teacherId: int
    date: str
    status: str
    classPeriod: int
    AID: Optional[int] = None