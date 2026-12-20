import sqlite3
import time
from typing import List


def _ensure_migrations_table(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS schema_migrations (
            version TEXT PRIMARY KEY,
            applied_at INTEGER NOT NULL
        )
        """
    )


def _applied_versions(conn: sqlite3.Connection) -> set:
    _ensure_migrations_table(conn)
    rows = conn.execute("SELECT version FROM schema_migrations").fetchall()
    return {r[0] for r in rows}


def _mark_applied(conn: sqlite3.Connection, version: str) -> None:
    conn.execute(
        "INSERT OR IGNORE INTO schema_migrations (version, applied_at) VALUES (?, ?)",
        (version, int(time.time())),
    )


def get_applied_migrations(conn: sqlite3.Connection) -> List[str]:
    _ensure_migrations_table(conn)
    rows = conn.execute("SELECT version FROM schema_migrations ORDER BY version ASC").fetchall()
    return [r[0] for r in rows]


def apply_admin_migrations(conn: sqlite3.Connection) -> List[str]:
    applied = _applied_versions(conn)
    newly_applied: List[str] = []

    if "v1_base_tables" not in applied:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS accounts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                full_name TEXT NOT NULL,
                role TEXT NOT NULL,
                unit TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                is_active INTEGER NOT NULL DEFAULT 1,
                created_at INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS sessions (
                token TEXT PRIMARY KEY,
                account_id INTEGER NOT NULL,
                expires_at INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS appeals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                staff_id TEXT NOT NULL,
                requested_by TEXT NOT NULL,
                note TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending_review',
                created_at INTEGER NOT NULL
            );
            """
        )
        _mark_applied(conn, "v1_base_tables")
        newly_applied.append("v1_base_tables")

    if "v2_vault_period_hmac" not in applied:
        _mark_applied(conn, "v2_vault_period_hmac")
        newly_applied.append("v2_vault_period_hmac")

    if "v3_learning_plan_and_sjt" not in applied:
        _mark_applied(conn, "v3_learning_plan_and_sjt")
        newly_applied.append("v3_learning_plan_and_sjt")

    if "v4_analytics_dimensions" not in applied:
        _mark_applied(conn, "v4_analytics_dimensions")
        newly_applied.append("v4_analytics_dimensions")

    return newly_applied


def apply_learner_migrations(conn: sqlite3.Connection) -> List[str]:
    applied = _applied_versions(conn)
    newly_applied: List[str] = []

    if "v1_base_tables" not in applied:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS accounts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                full_name TEXT NOT NULL,
                role_type TEXT NOT NULL,
                unit TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                is_active INTEGER NOT NULL DEFAULT 1,
                created_at INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS sessions (
                token TEXT PRIMARY KEY,
                account_id INTEGER NOT NULL,
                expires_at INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS assessments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                account_id INTEGER NOT NULL,
                period_type TEXT NOT NULL DEFAULT 'semester',
                term_label TEXT NOT NULL DEFAULT 'HK1 2026-2027',
                avg_score REAL NOT NULL,
                rank_label TEXT NOT NULL,
                scores_json TEXT NOT NULL,
                record_hmac TEXT NOT NULL DEFAULT '',
                created_at INTEGER NOT NULL
            );
            """
        )
        _mark_applied(conn, "v1_base_tables")
        newly_applied.append("v1_base_tables")

    if "v2_vault_period_hmac" not in applied:
        for alter_sql in (
            "ALTER TABLE assessments ADD COLUMN term_label TEXT NOT NULL DEFAULT 'HK1 2026-2027'",
            "ALTER TABLE assessments ADD COLUMN period_type TEXT NOT NULL DEFAULT 'semester'",
            "ALTER TABLE assessments ADD COLUMN record_hmac TEXT NOT NULL DEFAULT ''",
        ):
            try:
                conn.execute(alter_sql)
            except sqlite3.OperationalError:
                pass
        _mark_applied(conn, "v2_vault_period_hmac")
        newly_applied.append("v2_vault_period_hmac")

    if "v3_learning_plan_and_sjt" not in applied:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS learning_plan_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                account_id INTEGER NOT NULL,
                domain_code TEXT NOT NULL,
                title TEXT NOT NULL,
                micro_task TEXT NOT NULL,
                milestone_days INTEGER NOT NULL,
                due_date TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                evidence_url TEXT NOT NULL DEFAULT '',
                evidence_note TEXT NOT NULL DEFAULT '',
                review_status TEXT NOT NULL DEFAULT 'unreviewed',
                reviewer_note TEXT NOT NULL DEFAULT '',
                reviewed_by TEXT NOT NULL DEFAULT '',
                record_hmac TEXT NOT NULL DEFAULT '',
                created_at INTEGER NOT NULL,
                updated_at INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS sjt_attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                account_id INTEGER NOT NULL,
                overall_score REAL NOT NULL,
                accuracy_pct REAL NOT NULL,
                group_scores_json TEXT NOT NULL,
                answers_json TEXT NOT NULL,
                record_hmac TEXT NOT NULL DEFAULT '',
                created_at INTEGER NOT NULL
            );
            """
        )
        _mark_applied(conn, "v3_learning_plan_and_sjt")
        newly_applied.append("v3_learning_plan_and_sjt")

    if "v4_analytics_dimensions" not in applied:
        for alter_sql in (
            "ALTER TABLE accounts ADD COLUMN tenure_group TEXT NOT NULL DEFAULT ''",
            "ALTER TABLE accounts ADD COLUMN oecd_tier TEXT NOT NULL DEFAULT ''",
        ):
            try:
                conn.execute(alter_sql)
            except sqlite3.OperationalError:
                pass
        _mark_applied(conn, "v4_analytics_dimensions")
        newly_applied.append("v4_analytics_dimensions")

    return newly_applied
