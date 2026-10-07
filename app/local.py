"""
Local (desktop) mode: Clearbook running on someone's own Mac.

- One person per machine, so there's no login: every request is the single
  local user (created on first launch).
- Data lives in a private folder in the user's home
  (~/Library/Application Support/Clearbook on a Mac), so it survives
  quitting, restarts and app updates, and never leaves the computer.
- The secrets the app needs (the key that encrypts Plaid credentials, the
  cookie-signing key) are generated on first launch and kept in that folder
  -- nobody edits a .env.

Local mode is on by default in this edition; CLEARBOOK_LOCAL=0 turns it off
(the test suite uses that to exercise the multi-user code underneath).
"""
import json
import os
import secrets
import sys
from pathlib import Path


def is_local() -> bool:
    return os.getenv("CLEARBOOK_LOCAL", "1") != "0"


def data_dir() -> Path:
    override = os.getenv("CLEARBOOK_DATA_DIR")
    if override:
        return Path(override)
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "Clearbook"
    return Path.home() / ".clearbook"


def prepare_environment() -> None:
    """Point the app at the local data folder and load (or create) its
    secrets. Runs before the database and the app are imported. Explicit
    environment variables always win, so development can override."""
    folder = data_dir()
    folder.mkdir(parents=True, exist_ok=True)
    os.chmod(folder, 0o700)  # only this user can read their financial data

    secrets_file = folder / "secrets.json"
    if secrets_file.exists():
        stored = json.loads(secrets_file.read_text())
    else:
        from cryptography.fernet import Fernet

        stored = {
            "PLAID_TOKEN_KEY": Fernet.generate_key().decode(),
            "SESSION_SECRET": secrets.token_urlsafe(48),
        }
        # Created owner-only from the start, never world-readable even briefly.
        fd = os.open(secrets_file, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w") as f:
            json.dump(stored, f)

    for name, value in stored.items():
        os.environ.setdefault(name, value)
    os.environ.setdefault("DATABASE_URL", f"sqlite:///{folder / 'clearbook.db'}")


LOCAL_USER_EMAIL = "you@this-computer"


def local_user(db):
    """The one person using this copy of Clearbook (created on first use)."""
    from sqlalchemy import select

    from app.models import User

    user = db.scalar(select(User).where(User.is_demo == False).order_by(User.id).limit(1))  # noqa: E712
    if user is None:
        user = User(email=LOCAL_USER_EMAIL, password_hash="!local", password_salt="local")
        db.add(user)
        db.commit()
    return user
