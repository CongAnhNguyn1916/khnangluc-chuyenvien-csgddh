"""Quản lý 2 kho tài khoản & dữ liệu tách biệt hoàn toàn (SQLite): Admin Portal & Learner Portal."""

import hashlib
import hmac
import json
import os
import secrets
import sqlite3
import time
from typing import Dict, List, Optional

from src.fairness import apply_privacy_suppression
from src.psychometrics import mean

SESSION_TTL_SECONDS = 7 * 24 * 3600


def _hash_password(password: str, salt: Optional[str] = None) -> tuple:
    if salt is None:
        salt = secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 120_000)
    return dk.hex(), salt


def _verify_password(password: str, expected_hex: str, salt: str) -> bool:
    dk_hex, _ = _hash_password(password, salt)
    return hmac.compare_digest(dk_hex, expected_hex)


class DualPortalStore:
    """Quản lý 2 cơ sở dữ liệu SQLite độc lập cho Phân hệ Quản trị (/admin) và Phân hệ Tự đánh giá (/hocvien)."""

    def __init__(self, storage_dir: str):
        os.makedirs(storage_dir, exist_ok=True)
        self.admin_db_path = os.path.join(storage_dir, "admin_portal.db")
        self.learner_db_path = os.path.join(storage_dir, "learner_portal.db")
        self._init_admin_db()
        self._init_learner_db()

    def _connect(self, path: str) -> sqlite3.Connection:
        conn = sqlite3.connect(path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_admin_db(self):
        with self._connect(self.admin_db_path) as conn:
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
            cur = conn.execute("SELECT COUNT(*) AS c FROM accounts")
            if cur.fetchone()["c"] == 0:
                now = int(time.time())
                seeds = [
                    ("daotao_admin", "Nguyễn Thị Lan (Trưởng phòng)", "Trưởng phòng Đào tạo", "Phòng Đào tạo", "Admin@123"),
                    ("tccb_chuyenvien", "Trần Văn Minh (Chuyên viên)", "Chuyên viên TCCB", "Phòng Tổ chức – Cán bộ", "Tccb@123"),
                ]
                for uname, fname, role, unit, pwd in seeds:
                    ph, salt = _hash_password(pwd)
                    conn.execute(
                        "INSERT INTO accounts (username, full_name, role, unit, password_hash, salt, is_active, created_at) VALUES (?, ?, ?, ?, ?, ?, 1, ?)",
                        (uname, fname, role, unit, ph, salt, now),
                    )

    def _init_learner_db(self):
        with self._connect(self.learner_db_path) as conn:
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
                    avg_score REAL NOT NULL,
                    rank_label TEXT NOT NULL,
                    scores_json TEXT NOT NULL,
                    created_at INTEGER NOT NULL
                );
                """
            )
            cur = conn.execute("SELECT COUNT(*) AS c FROM accounts")
            if cur.fetchone()["c"] == 0:
                now = int(time.time())
                seeds = [
                    ("giaovien01", "Lê Minh Anh", "Giáo viên", "Trường THCS Thực hành", "Gv@12345"),
                    ("hocsinh01", "Phạm Gia Bảo", "Học sinh / Sinh viên", "Khoa Công nghệ thông tin", "Hs@12345"),
                ]
                for uname, fname, rtype, unit, pwd in seeds:
                    ph, salt = _hash_password(pwd)
                    conn.execute(
                        "INSERT INTO accounts (username, full_name, role_type, unit, password_hash, salt, is_active, created_at) VALUES (?, ?, ?, ?, ?, ?, 1, ?)",
                        (uname, fname, rtype, unit, ph, salt, now),
                    )

    def _db_path_for(self, portal: str) -> str:
        if portal == "admin":
            return self.admin_db_path
        if portal == "learner":
            return self.learner_db_path
        raise ValueError(f"Unknown portal: {portal}")

    def authenticate(self, portal: str, username: str, password: str) -> Optional[Dict]:
        db_path = self._db_path_for(portal)
        with self._connect(db_path) as conn:
            row = conn.execute("SELECT * FROM accounts WHERE username = ? AND is_active = 1", (username.strip(),)).fetchone()
            if not row or not _verify_password(password, row["password_hash"], row["salt"]):
                return None
            token = secrets.token_urlsafe(32)
            expires = int(time.time()) + SESSION_TTL_SECONDS
            conn.execute("INSERT INTO sessions (token, account_id, expires_at) VALUES (?, ?, ?)", (token, row["id"], expires))
            user = dict(row)
            user.pop("password_hash", None)
            user.pop("salt", None)
            return {"token": token, "user": user}

    def get_user_by_token(self, portal: str, token: Optional[str]) -> Optional[Dict]:
        if not token:
            return None
        db_path = self._db_path_for(portal)
        now = int(time.time())
        with self._connect(db_path) as conn:
            row = conn.execute(
                """
                SELECT a.* FROM sessions s
                JOIN accounts a ON a.id = s.account_id
                WHERE s.token = ? AND s.expires_at > ? AND a.is_active = 1
                """,
                (token, now),
            ).fetchone()
            if not row:
                return None
            user = dict(row)
            user.pop("password_hash", None)
            user.pop("salt", None)
            return user

    def logout(self, portal: str, token: Optional[str]) -> None:
        if not token:
            return
        db_path = self._db_path_for(portal)
        with self._connect(db_path) as conn:
            conn.execute("DELETE FROM sessions WHERE token = ?", (token,))

    def create_account(
        self, portal: str, username: str, full_name: str, role_or_type: str, unit: str, password: str
    ) -> Dict:
        username = username.strip()
        if not username or len(password) < 6:
            raise ValueError("Tên đăng nhập không được trống và mật khẩu tối thiểu 6 ký tự.")
        db_path = self._db_path_for(portal)
        ph, salt = _hash_password(password)
        now = int(time.time())
        col = "role" if portal == "admin" else "role_type"
        with self._connect(db_path) as conn:
            try:
                cur = conn.execute(
                    f"INSERT INTO accounts (username, full_name, {col}, unit, password_hash, salt, is_active, created_at) VALUES (?, ?, ?, ?, ?, ?, 1, ?)",
                    (username, full_name.strip() or username, role_or_type.strip(), unit.strip(), ph, salt, now),
                )
            except sqlite3.IntegrityError:
                raise ValueError(f"Tài khoản '{username}' đã tồn tại trong kho {portal}.")
            return {"id": cur.lastrowid, "username": username, "full_name": full_name, col: role_or_type, "unit": unit}

    def list_accounts(self, portal: str) -> List[Dict]:
        db_path = self._db_path_for(portal)
        col = "role" if portal == "admin" else "role_type"
        with self._connect(db_path) as conn:
            rows = conn.execute(
                f"SELECT id, username, full_name, {col}, unit, is_active, created_at FROM accounts ORDER BY id DESC"
            ).fetchall()
            return [dict(r) for r in rows]

    def save_appeal(self, staff_id: str, requested_by: str, note: str) -> Dict:
        now = int(time.time())
        with self._connect(self.admin_db_path) as conn:
            cur = conn.execute(
                "INSERT INTO appeals (staff_id, requested_by, note, status, created_at) VALUES (?, ?, ?, 'pending_review', ?)",
                (staff_id, requested_by, note, now),
            )
            return {"id": cur.lastrowid, "staff_id": staff_id, "status": "pending_review", "created_at": now}

    def list_appeals(self, limit: int = 20) -> List[Dict]:
        with self._connect(self.admin_db_path) as conn:
            rows = conn.execute(
                "SELECT id, staff_id, requested_by, note, status, created_at FROM appeals ORDER BY id DESC LIMIT ?",
                (int(limit),),
            ).fetchall()
            return [dict(r) for r in rows]

    def get_live_unit_analytics(self, min_group_size: int = 5) -> Dict:
        with self._connect(self.learner_db_path) as conn:
            rows = conn.execute(
                """
                SELECT a.unit, s.avg_score
                FROM assessments s
                JOIN accounts a ON a.id = s.account_id
                """
            ).fetchall()

        unit_scores: Dict[str, List[float]] = {}
        for r in rows:
            unit_name = (r["unit"] or "Chưa phân đơn vị").strip()
            unit_scores.setdefault(unit_name, []).append(float(r["avg_score"]))

        unit_counts = {u: len(vals) for u, vals in unit_scores.items()}
        suppression = apply_privacy_suppression(unit_counts, min_group_size=min_group_size)
        units_out = []
        for u, cnt in unit_counts.items():
            visible_cnt = suppression["display_counts"][u]
            is_suppressed = visible_cnt is None
            units_out.append(
                {
                    "unit": u,
                    "count": None if is_suppressed else visible_cnt,
                    "avg_score": None if is_suppressed else round(mean(unit_scores[u]), 2),
                    "suppressed": is_suppressed,
                }
            )
        return {
            "total_assessments": len(rows),
            "min_group_size": min_group_size,
            "primary_suppressed": suppression["primary_suppressed"],
            "complementary_suppressed": suppression["complementary_suppressed"],
            "units": units_out,
        }

    def save_learner_assessment(self, account_id: int, avg_score: float, rank_label: str, scores: List[float]) -> Dict:
        now = int(time.time())
        with self._connect(self.learner_db_path) as conn:
            cur = conn.execute(
                "INSERT INTO assessments (account_id, avg_score, rank_label, scores_json, created_at) VALUES (?, ?, ?, ?, ?)",
                (account_id, float(avg_score), rank_label, json.dumps(scores), now),
            )
            return {
                "id": cur.lastrowid,
                "avg_score": round(float(avg_score), 2),
                "rank_label": rank_label,
                "scores": scores,
                "created_at": now,
            }

    def list_learner_assessments(self, account_id: int) -> List[Dict]:
        with self._connect(self.learner_db_path) as conn:
            rows = conn.execute(
                "SELECT id, avg_score, rank_label, scores_json, created_at FROM assessments WHERE account_id = ? ORDER BY id DESC LIMIT 20",
                (account_id,),
            ).fetchall()
            out = []
            for r in rows:
                d = dict(r)
                d["scores"] = json.loads(d.pop("scores_json"))
                out.append(d)
            return out
