"""
The local (desktop) edition: no login, one person per Mac, data and
secrets in a private folder, Sandbox or Production Plaid keys, a Quit
button. Runs with local mode switched on for each test.
"""
import os
import stat

import pytest
from fastapi.testclient import TestClient

BASE = "http://127.0.0.1"


@pytest.fixture()
def local(monkeypatch, tmp_path):
    monkeypatch.setenv("CLEARBOOK_LOCAL", "1")
    from app.main import app
    with TestClient(app, base_url=BASE) as c:
        yield c


def test_no_login_needed(local):
    r = local.get("/", follow_redirects=False)
    assert r.status_code == 200 and "No accounts connected" in r.text
    assert "Quit" in r.text and "Log out" not in r.text
    for path in ["/landing", "/login", "/signup"]:
        assert local.get(path, follow_redirects=False).headers["location"] == "/"
    assert local.post("/demo", follow_redirects=False).headers["location"] == "/"


def test_one_local_user_everywhere(local):
    from app.database import SessionLocal
    from app.local import local_user

    db = SessionLocal()
    first, again = local_user(db).id, local_user(db).id
    db.close()
    assert first == again
    local.post("/manual/start")
    assert "Cash" in local.get("/accounts").text


def test_production_keys_allowed_locally(local):
    from unittest.mock import patch

    import app.routers.auth as auth_routes
    from app.database import SessionLocal
    from app.local import local_user

    assert "Production" in local.get("/setup/plaid").text
    with patch.object(auth_routes, "create_link_token", return_value="ok") as called:
        local.post("/setup/plaid", data={"client_id": "a1b2c3d4e5f6a7b8c9d0e1f2",
                                         "secret": "0123456789abcdef0123456789abcd", "env": "production"})
    assert called.call_args.args[0].env == "production"
    db = SessionLocal()
    assert local_user(db).plaid_env == "production"
    db.close()


def test_quit_stops_the_app(local):
    from unittest.mock import patch

    with patch("threading.Timer") as timer:
        r = local.post("/quit")
    assert r.status_code == 200 and "Clearbook has quit" in r.text
    assert timer.called  # the shutdown is scheduled


def test_data_folder_is_private(tmp_path, monkeypatch):
    from app import local as local_mod

    folder = tmp_path / "Clearbook"
    monkeypatch.setenv("CLEARBOOK_DATA_DIR", str(folder))
    for name in ("PLAID_TOKEN_KEY", "SESSION_SECRET", "DATABASE_URL"):
        monkeypatch.delenv(name, raising=False)
    local_mod.prepare_environment()
    assert stat.S_IMODE(os.stat(folder).st_mode) == 0o700
    assert stat.S_IMODE(os.stat(folder / "secrets.json").st_mode) == 0o600
    assert os.environ["DATABASE_URL"].endswith("Clearbook/clearbook.db")
    key = os.environ["PLAID_TOKEN_KEY"]
    monkeypatch.delenv("PLAID_TOKEN_KEY")
    local_mod.prepare_environment()  # second launch reuses the same secrets
    assert os.environ["PLAID_TOKEN_KEY"] == key
