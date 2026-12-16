"""PostgreSQL transport for the same transactional CRM schema."""

from contextlib import contextmanager
from pathlib import Path
import psycopg

from psycopg import sql

SCHEMA = "leadpilot"


class Session:
    def __init__(self, conn):
        self.conn = conn

    def execute(self, statement, params=()):
        return self.conn.execute(statement.replace("?", "%s"), params)


@contextmanager
def postgres(dsn):
    with psycopg.connect(dsn, connect_timeout=6, prepare_threshold=None) as conn:
        # Shared application lock serialises short ledger updates, including first migration.
        conn.execute("SELECT pg_advisory_xact_lock(874132291)")
        conn.execute(
            sql.SQL("CREATE SCHEMA IF NOT EXISTS {}").format(sql.Identifier(SCHEMA))
        )
        conn.execute(
            sql.SQL("SET LOCAL search_path TO {}").format(sql.Identifier(SCHEMA))
        )
        if not conn.execute("SELECT to_regclass('meetings')").fetchone()[0]:
            for statement in Path("schema.sql").read_text().split(";"):
                if statement.strip():
                    conn.execute(statement)
        yield Session(conn)
