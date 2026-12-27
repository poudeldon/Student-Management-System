from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_student_cannot_access_teacher_api():
    login_res = client.post(
        "/login",
        data={"username": "student1", "password": "student123"},
        follow_redirects=False,
    )
    assert login_res.status_code == 303
    res = client.post(
        "/api/attendance",
        data={
            "sid": 1,
            "tid": 1,
            "date": "2026-12-27",
            "status": "Present",
            "class_period": 1,
        },
    )
    assert res.status_code == 403