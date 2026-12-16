import os
import uuid
import pytest


@pytest.fixture(autouse=True)
def isolate_external(monkeypatch):
    """Never target a configured production service in tests."""
    for k in (
        "GOOGLE_CALENDAR_TOKEN",
        "GOOGLE_CALENDAR_ID",
        "DATABASE_URL",
        "MODEL",
        "ADMIN_KEY",
        "WEBHOOK_KEY",
    ):
        monkeypatch.delenv(k, raising=False)
    dsn = os.getenv("TEST_POSTGRES_URL")
    if not dsn:
        yield
        return
    import psycopg
    from psycopg import sql

    schema = "qa_" + uuid.uuid4().hex
    monkeypatch.setenv("DATABASE_URL", dsn)
    import storage

    monkeypatch.setattr(storage, "SCHEMA", schema)
    try:
        yield
    finally:
        with psycopg.connect(dsn) as conn:
            conn.execute(
                sql.SQL("DROP SCHEMA IF EXISTS {} CASCADE").format(
                    sql.Identifier(schema)
                )
            )
