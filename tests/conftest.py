import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ["DATABASE_URL"] = "sqlite://"  # in-memory; never touches instance/neurobeat.db
os.environ.setdefault("SECRET_KEY", "test-secret")
os.environ.pop("LLM_PROVIDER", None)
os.environ.pop("LLM_API_KEY", None)

from app import app as flask_app, db, throttle  # noqa: E402
import routes  # noqa: E402,F401
from models import User, PatientProfile, ClinicianProfile  # noqa: E402


@pytest.fixture()
def app():
    flask_app.config.update(TESTING=True)
    with flask_app.app_context():
        db.drop_all()
        db.create_all()
        throttle._failures.clear()
        clin = User(username="doc", email="d@x.org", user_type="clinician", first_name="D", last_name="C")
        clin.set_password("pw-doc-123")
        pat = User(username="pat", email="p@x.org", user_type="patient", first_name="P", last_name="T")
        pat.set_password("pw-pat-123")
        other = User(username="doc2", email="d2@x.org", user_type="clinician", first_name="E", last_name="F")
        other.set_password("pw-doc2-123")
        db.session.add_all([clin, pat, other])
        db.session.flush()
        db.session.add_all([ClinicianProfile(user_id=clin.id), ClinicianProfile(user_id=other.id)])
        db.session.add(PatientProfile(user_id=pat.id, condition="parkinsons", assigned_clinician_id=clin.id,
                                      baseline_cadence=100, target_cadence=110))
        db.session.commit()
        yield flask_app


@pytest.fixture()
def client(app):
    return app.test_client()


def csrf(client):
    client.get("/")
    with client.session_transaction() as s:
        return s["_csrf"]


def login(client, username, password):
    token = csrf(client)
    return client.post("/login", data={"username": username, "password": password, "csrf_token": token})
