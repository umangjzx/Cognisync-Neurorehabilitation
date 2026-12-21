from datetime import datetime

from app import db
from models import PatientProfile, TherapySession, User
from tests.conftest import csrf, login


def test_post_without_csrf_rejected(client):
    r = client.post("/login", data={"username": "doc", "password": "pw-doc-123"})
    assert r.status_code == 302 and "user_id" not in dict(client.session_transaction().__enter__())


def test_login_ok_and_session_rotation(client):
    assert login(client, "doc", "pw-doc-123").status_code == 302
    with client.session_transaction() as s:
        assert s["user_id"] and s["user_type"] == "clinician"


def test_login_throttle_locks_after_failures(client):
    for _ in range(5):
        login(client, "doc", "wrong")
    login(client, "doc", "pw-doc-123")  # correct password but locked out
    with client.session_transaction() as s:
        assert "user_id" not in s


def test_security_headers(client):
    r = client.get("/")
    assert r.headers["X-Content-Type-Options"] == "nosniff" and r.headers["X-Frame-Options"]


def test_csrf_meta_in_page(client):
    assert b'name="csrf-token"' in client.get("/").data


def _patient_session(app):
    with app.app_context():
        prof = PatientProfile.query.first()
        s = TherapySession(patient_id=prof.id, session_type="gait_trainer", initial_bpm=80, target_bpm=100,
                           start_time=datetime.utcnow())
        db.session.add(s)
        db.session.commit()
        return s.id


def test_session_update_adaptive_and_csrf_header(app, client):
    sid = _patient_session(app)
    login(client, "pat", "pw-pat-123")
    tok = csrf(client)
    r = client.post("/session/update", json={"session_id": sid, "current_bpm": 80, "sync_accuracy": 40})
    assert r.status_code == 400  # missing CSRF header
    r = client.post("/session/update", json={"session_id": sid, "current_bpm": 80, "sync_accuracy": 40},
                    headers={"X-CSRF-Token": tok})
    body = r.get_json()
    assert r.status_code == 200 and body["adjusted_bpm"] < 80 and "reason" in body
    assert r.headers["Cache-Control"] == "no-store"


def test_insights_clinician_only_and_scoped(app, client):
    with app.app_context():
        pid = PatientProfile.query.first().id
    login(client, "pat", "pw-pat-123")
    assert client.get(f"/api/patient/{pid}/insights").status_code == 403  # patient may not read clinician insights
    client.get("/logout")
    login(client, "doc2", "pw-doc2-123")
    assert client.get(f"/api/patient/{pid}/insights").status_code == 401  # not the assigned clinician
    client.get("/logout")
    login(client, "doc", "pw-doc-123")
    r = client.get(f"/api/patient/{pid}/insights")
    assert r.status_code == 200 and r.get_json()["mode"] == "rules"
