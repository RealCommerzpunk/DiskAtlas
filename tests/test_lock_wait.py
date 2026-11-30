"""Während ein Agent indiziert, ist die SQLite-Datenbank oft gesperrt. Die Weboberfläche darf
dadurch nicht stillstehen (gemeldet 30.11.: ein Klick dauerte zwei Minuten)."""

import asyncio
import sqlite3
import time

from fastapi.testclient import TestClient
from sqlalchemy import select

from diskatlas.config import Config
from diskatlas.db.models import Client, User
from diskatlas.services import users
from diskatlas.web import auth
from diskatlas.web.app import create_app


def _token(db) -> str:
    with db.session() as s:
        users.bootstrap_master(s, "geheimgeheim")
        _, token = users.create_client(s, s.scalar(select(User)), "pc")
    return token


def _hold_write_lock(db) -> sqlite3.Connection:
    """Eine zweite Verbindung hält die Schreibsperre – so wie ein Agent mitten im Einfügen."""
    other = sqlite3.connect(db.engine.url.database, timeout=0, isolation_level=None)
    other.execute("BEGIN IMMEDIATE")
    return other


def test_last_seen_waits_only_briefly_for_a_locked_database(db):
    token = _token(db)
    other = _hold_write_lock(db)
    try:
        with db.session() as s:
            started = time.monotonic()
            client = users.find_client_by_token(s, token)
            waited = time.monotonic() - started
            assert client is not None, "die Anmeldung gelingt trotzdem"
            assert waited < 5, f"hat {waited:.1f} s auf die Sperre gewartet (früher bis 30 s)"
            timeout = s.connection().exec_driver_sql("PRAGMA busy_timeout").scalar()
            assert timeout == 30000, "die normale Wartezeit gilt danach wieder"
    finally:
        other.rollback()
        other.close()
    with db.session() as s:  # ohne Sperre wird `last_seen` wie gewohnt geschrieben
        users.find_client_by_token(s, token)
    with db.session() as s:
        assert s.scalar(select(Client)).last_seen is not None


def test_authentication_runs_outside_the_event_loop(db, tmp_path, monkeypatch):
    """Die Anmeldeprüfung fragt die Datenbank ab; in der Ereignisschleife würde jede Wartezeit
    alle anderen Anfragen mit anhalten."""
    token = _token(db)
    cfg = Config()
    cfg.server.password = "geheimgeheim"
    app = TestClient(create_app(cfg, db, bays_path=tmp_path / "none.json"), follow_redirects=False)
    real, on_loop = auth.identify, []

    def spy(request, allow_cookie=True):
        try:
            asyncio.get_running_loop()
            on_loop.append(True)
        except RuntimeError:
            on_loop.append(False)
        return real(request, allow_cookie=allow_cookie)

    monkeypatch.setattr(auth, "identify", spy)
    assert app.get("/api/v1/stats", headers={"Authorization": f"Bearer {token}"}).status_code == 200
    assert on_loop == [False]
