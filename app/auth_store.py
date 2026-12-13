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


def _safe_chmod(path: str, mode: int) -> None:
    try:
        os.chmod(path, mode)
    except OSError:
        pass


def _load_or_create_vault_key(storage_dir: str) -> bytes:
    key_path = os.path.join(storage_dir, ".vault_key")
    if os.path.exists(key_path):
        with open(key_path, "r", encoding="utf-8") as f:
            raw = f.read().strip()
        if raw:
            _safe_chmod(key_path, 0o600)
            return bytes.fromhex(raw)
    key = secrets.token_bytes(32)
    with open(key_path, "w", encoding="utf-8") as f:
        f.write(key.hex())
    _safe_chmod(key_path, 0o600)
    return key


class DualPortalStore:
    """Quản lý 2 cơ sở dữ liệu SQLite độc lập cho Phân hệ Quản trị (/admin) và Phân hệ Tự đánh giá (/hocvien)."""

    def __init__(self, storage_dir: str):
        os.makedirs(storage_dir, exist_ok=True)
        _safe_chmod(storage_dir, 0o700)
        self.storage_dir = storage_dir
        self.backup_dir = os.path.join(storage_dir, "backups")
        os.makedirs(self.backup_dir, exist_ok=True)
        _safe_chmod(self.backup_dir, 0o700)
        self.vault_key = _load_or_create_vault_key(storage_dir)
        self.admin_db_path = os.path.join(storage_dir, "admin_portal.db")
        self.learner_db_path = os.path.join(storage_dir, "learner_portal.db")
        self._init_admin_db()
        self._init_learner_db()
        _safe_chmod(self.admin_db_path, 0o600)
        _safe_chmod(self.learner_db_path, 0o600)

    def _connect(self, path: str) -> sqlite3.Connection:
        conn = sqlite3.connect(path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode = WAL")
        conn.execute("PRAGMA synchronous = FULL")
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def _sign_assessment(
        self,
        account_id: int,
        period_type: str,
        term_label: str,
        avg_score: float,
        rank_label: str,
        scores_json: str,
        created_at: int,
    ) -> str:
        payload = f"{int(account_id)}|{period_type}|{term_label}|{float(avg_score):.4f}|{rank_label}|{scores_json}|{int(created_at)}"
        return hmac.new(self.vault_key, payload.encode("utf-8"), hashlib.sha256).hexdigest()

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
            for alter_sql in (
                "ALTER TABLE assessments ADD COLUMN term_label TEXT NOT NULL DEFAULT 'HK1 2026-2027'",
                "ALTER TABLE assessments ADD COLUMN period_type TEXT NOT NULL DEFAULT 'semester'",
                "ALTER TABLE assessments ADD COLUMN record_hmac TEXT NOT NULL DEFAULT ''",
            ):
                try:
                    conn.execute(alter_sql)
                except sqlite3.OperationalError:
                    pass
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
            cnt_ass = conn.execute("SELECT COUNT(*) AS c FROM assessments").fetchone()["c"]
            if cnt_ass == 0:
                now = int(time.time())
                seed_trajectories = {
                    "hocsinh01": [
                        ("semester", "HK1 2025-2026", 2.55, "CB1 (Cần hỗ trợ)", [2.7, 2.7, 1.8, 2.7, 2.7, 2.7], now - 160 * 86400),
                        ("semester", "HK2 2025-2026", 3.18, "TC1 / CB2", [3.8, 2.7, 2.7, 3.8, 2.7, 3.4], now - 80 * 86400),
                        ("semester", "HK1 2026-2027", 3.82, "TC2 (Thành thạo)", [3.8, 3.8, 3.8, 3.8, 3.8, 3.9], now - 7 * 86400),
                    ],
                    "giaovien01": [
                        ("semester", "HK1 2025-2026", 3.05, "TC1 / CB2", [3.8, 3.8, 2.7, 3.8, 2.4, 1.8], now - 160 * 86400),
                        ("semester", "HK2 2025-2026", 3.63, "TC2 (Thành thạo)", [3.8, 3.8, 3.8, 3.8, 3.8, 2.8], now - 80 * 86400),
                        ("semester", "HK1 2026-2027", 3.28, "TC1 / CB2", [3.8, 3.8, 2.7, 3.8, 2.9, 2.7], now - 7 * 86400),
                    ],
                }
                for uname, traj in seed_trajectories.items():
                    row = conn.execute("SELECT id FROM accounts WHERE username = ?", (uname,)).fetchone()
                    if row:
                        for ptype, term, avg_s, rnk, scs, ts in traj:
                            s_json = json.dumps(scs)
                            sig = self._sign_assessment(row["id"], ptype, term, avg_s, rnk, s_json, ts)
                            conn.execute(
                                "INSERT INTO assessments (account_id, period_type, term_label, avg_score, rank_label, scores_json, record_hmac, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                                (row["id"], ptype, term, avg_s, rnk, s_json, sig, ts),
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

    def save_learner_assessment(
        self,
        account_id: int,
        avg_score: float,
        rank_label: str,
        scores: List[float],
        term_label: str = "HK2 2026-2027",
        period_type: str = "semester",
    ) -> Dict:
        now = int(time.time())
        clean_type = "month" if (period_type or "").strip().lower() == "month" else "semester"
        clean_term = (term_label or "HK2 2026-2027").strip()[:40]
        scores_json = json.dumps(scores)
        avg_val = round(float(avg_score), 4)
        sig = self._sign_assessment(account_id, clean_type, clean_term, avg_val, rank_label, scores_json, now)
        with self._connect(self.learner_db_path) as conn:
            cur = conn.execute(
                "INSERT INTO assessments (account_id, period_type, term_label, avg_score, rank_label, scores_json, record_hmac, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (account_id, clean_type, clean_term, avg_val, rank_label, scores_json, sig, now),
            )
            return {
                "id": cur.lastrowid,
                "period_type": clean_type,
                "term_label": clean_term,
                "avg_score": round(avg_val, 2),
                "rank_label": rank_label,
                "scores": scores,
                "integrity_verified": True,
                "created_at": now,
            }

    def list_learner_assessments(self, account_id: int, period_type: Optional[str] = None) -> List[Dict]:
        query = (
            "SELECT id, period_type, term_label, avg_score, rank_label, scores_json, record_hmac, created_at "
            "FROM assessments WHERE account_id = ?"
        )
        params: List = [account_id]
        if period_type in ("semester", "month"):
            query += " AND period_type = ?"
            params.append(period_type)
        query += " ORDER BY id DESC LIMIT 30"
        with self._connect(self.learner_db_path) as conn:
            rows = conn.execute(query, tuple(params)).fetchall()
            out = []
            for r in rows:
                d = dict(r)
                raw_json = d.pop("scores_json")
                rec_hmac = d.pop("record_hmac", "") or ""
                expected = self._sign_assessment(
                    account_id,
                    d["period_type"],
                    d["term_label"],
                    d["avg_score"],
                    d["rank_label"],
                    raw_json,
                    d["created_at"],
                )
                d["scores"] = json.loads(raw_json)
                d["avg_score"] = round(float(d["avg_score"]), 2)
                d["integrity_verified"] = bool(rec_hmac) and hmac.compare_digest(rec_hmac, expected)
                out.append(d)
            return out

    def verify_learner_vault_integrity(self, account_id: int) -> Dict:
        items = self.list_learner_assessments(account_id)
        total = len(items)
        verified = sum(1 for it in items if it.get("integrity_verified"))
        tampered = total - verified
        return {
            "total_records": total,
            "verified_records": verified,
            "tampered_records": tampered,
            "vault_ok": tampered == 0,
        }

    def create_safe_backup(self) -> Dict:
        ts = time.strftime("%Y%m%d_%H%M%S", time.localtime())
        results = {}
        for label, src_path in (("admin", self.admin_db_path), ("learner", self.learner_db_path)):
            dst_name = f"{label}_portal_{ts}.db"
            dst_path = os.path.join(self.backup_dir, dst_name)
            with self._connect(src_path) as src_conn:
                dst_conn = sqlite3.connect(dst_path)
                try:
                    src_conn.backup(dst_conn)
                finally:
                    dst_conn.close()
            _safe_chmod(dst_path, 0o600)
            with open(dst_path, "rb") as f:
                digest = hashlib.sha256(f.read()).hexdigest()
            results[label] = {"filename": dst_name, "sha256": digest}
        return {"timestamp": ts, "backups": results}
