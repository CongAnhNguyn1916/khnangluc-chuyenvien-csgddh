import hashlib
import hmac
import json
import os
import secrets
import sqlite3
import time
from typing import Dict, List, Optional

from app.migrations import (
    apply_admin_migrations,
    apply_learner_migrations,
    get_applied_migrations,
)
from src.fairness import apply_privacy_suppression
from src.psychometrics import mean

SESSION_TTL_SECONDS = 7 * 24 * 3600
VALID_PLAN_STATUSES = ("pending", "in_progress", "completed")
VALID_REVIEW_STATUSES = ("unreviewed", "approved", "needs_revision")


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


def _sanitize_evidence_url(url: str) -> str:
    cleaned = (url or "").strip()
    if not cleaned:
        return ""
    lower = cleaned.lower()
    if not (lower.startswith("https://") or lower.startswith("http://")):
        raise ValueError("Liên kết minh chứng chỉ chấp nhận http:// hoặc https://.")
    return cleaned[:500]


class DualPortalStore:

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

    def _sign_learning_plan_item(
        self,
        account_id: int,
        domain_code: str,
        title: str,
        milestone_days: int,
        due_date: str,
        status: str,
        evidence_url: str,
        review_status: str,
        updated_at: int,
    ) -> str:
        payload = f"LP|{int(account_id)}|{domain_code}|{title}|{int(milestone_days)}|{due_date}|{status}|{evidence_url}|{review_status}|{int(updated_at)}"
        return hmac.new(self.vault_key, payload.encode("utf-8"), hashlib.sha256).hexdigest()

    def _sign_sjt_attempt(
        self,
        account_id: int,
        overall_score: float,
        accuracy_pct: float,
        group_scores_json: str,
        answers_json: str,
        created_at: int,
    ) -> str:
        payload = f"SJT|{int(account_id)}|{float(overall_score):.4f}|{float(accuracy_pct):.4f}|{group_scores_json}|{answers_json}|{int(created_at)}"
        return hmac.new(self.vault_key, payload.encode("utf-8"), hashlib.sha256).hexdigest()

    def _init_admin_db(self):
        with self._connect(self.admin_db_path) as conn:
            apply_admin_migrations(conn)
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
            apply_learner_migrations(conn)
            cur = conn.execute("SELECT COUNT(*) AS c FROM accounts")
            if cur.fetchone()["c"] == 0:
                now = int(time.time())
                seeds = [
                    ("giaovien01", "Lê Minh Anh", "Giáo viên", "Trường THCS Thực hành", "Gv@12345", "3-5 năm", "Chuyên viên"),
                    ("hocsinh01", "Phạm Gia Bảo", "Học sinh / Sinh viên", "Khoa Công nghệ thông tin", "Hs@12345", "<3 năm", "Chuyên viên"),
                ]
                for uname, fname, rtype, unit, pwd, tgroup, otier in seeds:
                    ph, salt = _hash_password(pwd)
                    conn.execute(
                        "INSERT INTO accounts (username, full_name, role_type, unit, password_hash, salt, tenure_group, oecd_tier, is_active, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 1, ?)",
                        (uname, fname, rtype, unit, ph, salt, tgroup, otier, now),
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

    def get_schema_versions(self) -> Dict[str, List[str]]:
        with self._connect(self.admin_db_path) as aconn:
            admin_vers = get_applied_migrations(aconn)
        with self._connect(self.learner_db_path) as lconn:
            learner_vers = get_applied_migrations(lconn)
        return {"admin": admin_vers, "learner": learner_vers}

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
        self,
        portal: str,
        username: str,
        full_name: str,
        role_or_type: str,
        unit: str,
        password: str,
        tenure_group: str = "",
        oecd_tier: str = "",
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
                if portal == "learner":
                    cur = conn.execute(
                        f"INSERT INTO accounts (username, full_name, {col}, unit, password_hash, salt, tenure_group, oecd_tier, is_active, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 1, ?)",
                        (
                            username,
                            full_name.strip() or username,
                            role_or_type.strip(),
                            unit.strip(),
                            ph,
                            salt,
                            (tenure_group or "").strip()[:40],
                            (oecd_tier or "").strip()[:40],
                            now,
                        ),
                    )
                else:
                    cur = conn.execute(
                        f"INSERT INTO accounts (username, full_name, {col}, unit, password_hash, salt, is_active, created_at) VALUES (?, ?, ?, ?, ?, ?, 1, ?)",
                        (username, full_name.strip() or username, role_or_type.strip(), unit.strip(), ph, salt, now),
                    )
            except sqlite3.IntegrityError:
                raise ValueError(f"Tài khoản '{username}' đã tồn tại trong kho {portal}.")
            return {
                "id": cur.lastrowid,
                "username": username,
                "full_name": full_name,
                col: role_or_type,
                "unit": unit,
                "tenure_group": (tenure_group or "").strip(),
                "oecd_tier": (oecd_tier or "").strip(),
            }

    def list_accounts(self, portal: str) -> List[Dict]:
        db_path = self._db_path_for(portal)
        col = "role" if portal == "admin" else "role_type"
        extra = ", tenure_group, oecd_tier" if portal == "learner" else ""
        with self._connect(db_path) as conn:
            rows = conn.execute(
                f"SELECT id, username, full_name, {col}, unit{extra}, is_active, created_at FROM accounts ORDER BY id DESC"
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

    def _aggregate_dimension(self, buckets: Dict[str, List[float]], min_group_size: int) -> Dict:
        counts = {k: len(v) for k, v in buckets.items()}
        supp = apply_privacy_suppression(counts, min_group_size=min_group_size)
        rows = []
        for k in sorted(counts.keys()):
            visible_cnt = supp["display_counts"][k]
            is_suppressed = visible_cnt is None
            rows.append(
                {
                    "group": k,
                    "count": None if is_suppressed else visible_cnt,
                    "avg_score": None if is_suppressed else round(mean(buckets[k]), 2),
                    "suppressed": is_suppressed,
                }
            )
        return {
            "primary_suppressed": supp["primary_suppressed"],
            "complementary_suppressed": supp["complementary_suppressed"],
            "groups": rows,
        }

    def get_live_unit_analytics(self, min_group_size: int = 5) -> Dict:
        with self._connect(self.learner_db_path) as conn:
            rows = conn.execute(
                """
                SELECT a.unit, a.tenure_group, a.oecd_tier, s.avg_score
                FROM assessments s
                JOIN accounts a ON a.id = s.account_id
                """
            ).fetchall()

        unit_scores: Dict[str, List[float]] = {}
        tenure_scores: Dict[str, List[float]] = {
            "<3 năm": [],
            "3-5 năm": [],
            "6-10 năm": [],
            ">10 năm": [],
        }
        tier_scores: Dict[str, List[float]] = {
            "Chuyên viên": [],
            "Chuyên viên chính": [],
            "Lãnh đạo phòng": [],
        }
        for r in rows:
            sc = float(r["avg_score"])
            unit_name = (r["unit"] or "Chưa phân đơn vị").strip()
            unit_scores.setdefault(unit_name, []).append(sc)
            t_val = (r["tenure_group"] or "").strip()
            if t_val:
                tenure_scores.setdefault(t_val, []).append(sc)
            tier_val = (r["oecd_tier"] or "").strip()
            if tier_val:
                tier_scores.setdefault(tier_val, []).append(sc)

        unit_counts = {u: len(vals) for u, vals in unit_scores.items()}
        suppression = apply_privacy_suppression(unit_counts, min_group_size=min_group_size)
        units_out = []
        for u in unit_counts:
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
        tenure_active = {k: v for k, v in tenure_scores.items() if len(v) > 0}
        tier_active = {k: v for k, v in tier_scores.items() if len(v) > 0}
        return {
            "total_assessments": len(rows),
            "min_group_size": min_group_size,
            "primary_suppressed": suppression["primary_suppressed"],
            "complementary_suppressed": suppression["complementary_suppressed"],
            "units": units_out,
            "by_tenure": self._aggregate_dimension(tenure_active, min_group_size),
            "by_oecd_tier": self._aggregate_dimension(tier_active, min_group_size),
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

    def create_learning_plan(self, account_id: int, plan_items: List[Dict]) -> List[Dict]:
        now = int(time.time())
        with self._connect(self.learner_db_path) as conn:
            conn.execute("DELETE FROM learning_plan_items WHERE account_id = ?", (int(account_id),))
            for item in plan_items:
                domain_code = str(item["domain_code"]).strip()[:16]
                title = str(item["title"]).strip()[:160]
                micro_task = str(item["micro_task"]).strip()[:500]
                milestone_days = int(item["milestone_days"])
                due_date = str(item["due_date"]).strip()[:20]
                sig = self._sign_learning_plan_item(
                    account_id,
                    domain_code,
                    title,
                    milestone_days,
                    due_date,
                    "pending",
                    "",
                    "unreviewed",
                    now,
                )
                conn.execute(
                    """
                    INSERT INTO learning_plan_items (
                        account_id, domain_code, title, micro_task, milestone_days, due_date,
                        status, evidence_url, evidence_note, review_status, reviewer_note,
                        reviewed_by, record_hmac, created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, 'pending', '', '', 'unreviewed', '', '', ?, ?, ?)
                    """,
                    (account_id, domain_code, title, micro_task, milestone_days, due_date, sig, now, now),
                )
        return self.list_learning_plan(account_id)

    def _hydrate_plan_row(self, row: sqlite3.Row) -> Dict:
        d = dict(row)
        rec_hmac = d.pop("record_hmac", "") or ""
        expected = self._sign_learning_plan_item(
            d["account_id"],
            d["domain_code"],
            d["title"],
            d["milestone_days"],
            d["due_date"],
            d["status"],
            d["evidence_url"],
            d["review_status"],
            d["updated_at"],
        )
        d["integrity_verified"] = bool(rec_hmac) and hmac.compare_digest(rec_hmac, expected)
        return d

    def list_learning_plan(self, account_id: int) -> List[Dict]:
        with self._connect(self.learner_db_path) as conn:
            rows = conn.execute(
                """
                SELECT * FROM learning_plan_items
                WHERE account_id = ?
                ORDER BY milestone_days ASC, id ASC
                """,
                (int(account_id),),
            ).fetchall()
            return [self._hydrate_plan_row(r) for r in rows]

    def update_learning_plan_item(
        self,
        account_id: int,
        item_id: int,
        status: str,
        evidence_url: str = "",
        evidence_note: str = "",
    ) -> Dict:
        clean_status = (status or "").strip().lower()
        if clean_status not in VALID_PLAN_STATUSES:
            raise ValueError("Trạng thái học tập không hợp lệ.")
        clean_url = _sanitize_evidence_url(evidence_url)
        clean_note = (evidence_note or "").strip()[:500]
        now = int(time.time())
        with self._connect(self.learner_db_path) as conn:
            row = conn.execute(
                "SELECT * FROM learning_plan_items WHERE id = ?",
                (int(item_id),),
            ).fetchone()
            if not row or int(row["account_id"]) != int(account_id):
                raise PermissionError("Không tìm thấy mục học tập thuộc tài khoản của bạn.")
            sig = self._sign_learning_plan_item(
                account_id,
                row["domain_code"],
                row["title"],
                row["milestone_days"],
                row["due_date"],
                clean_status,
                clean_url,
                row["review_status"],
                now,
            )
            conn.execute(
                """
                UPDATE learning_plan_items
                SET status = ?, evidence_url = ?, evidence_note = ?, record_hmac = ?, updated_at = ?
                WHERE id = ? AND account_id = ?
                """,
                (clean_status, clean_url, clean_note, sig, now, int(item_id), int(account_id)),
            )
            updated = conn.execute("SELECT * FROM learning_plan_items WHERE id = ?", (int(item_id),)).fetchone()
            return self._hydrate_plan_row(updated)

    def list_all_learning_plans_for_admin(self, limit: int = 100) -> List[Dict]:
        with self._connect(self.learner_db_path) as conn:
            rows = conn.execute(
                """
                SELECT p.*, a.username, a.full_name, a.role_type, a.unit
                FROM learning_plan_items p
                JOIN accounts a ON a.id = p.account_id
                ORDER BY p.updated_at DESC, p.id DESC
                LIMIT ?
                """,
                (int(limit),),
            ).fetchall()
            out = []
            for r in rows:
                d = self._hydrate_plan_row(r)
                out.append(d)
            return out

    def review_learning_plan_item(
        self,
        item_id: int,
        review_status: str,
        reviewer_note: str,
        reviewed_by: str,
    ) -> Dict:
        clean_review = (review_status or "").strip().lower()
        if clean_review not in VALID_REVIEW_STATUSES:
            raise ValueError("Trạng thái duyệt không hợp lệ.")
        clean_note = (reviewer_note or "").strip()[:500]
        clean_by = (reviewed_by or "").strip()[:80]
        now = int(time.time())
        with self._connect(self.learner_db_path) as conn:
            row = conn.execute("SELECT * FROM learning_plan_items WHERE id = ?", (int(item_id),)).fetchone()
            if not row:
                raise ValueError("Không tìm thấy mục kế hoạch học tập.")
            sig = self._sign_learning_plan_item(
                row["account_id"],
                row["domain_code"],
                row["title"],
                row["milestone_days"],
                row["due_date"],
                row["status"],
                row["evidence_url"],
                clean_review,
                now,
            )
            conn.execute(
                """
                UPDATE learning_plan_items
                SET review_status = ?, reviewer_note = ?, reviewed_by = ?, record_hmac = ?, updated_at = ?
                WHERE id = ?
                """,
                (clean_review, clean_note, clean_by, sig, now, int(item_id)),
            )
            updated = conn.execute(
                """
                SELECT p.*, a.username, a.full_name, a.role_type, a.unit
                FROM learning_plan_items p
                JOIN accounts a ON a.id = p.account_id
                WHERE p.id = ?
                """,
                (int(item_id),),
            ).fetchone()
            return self._hydrate_plan_row(updated)

    def save_sjt_attempt(
        self,
        account_id: int,
        overall_score: float,
        accuracy_pct: float,
        group_scores: Dict[str, float],
        answers: Dict[str, str],
    ) -> Dict:
        now = int(time.time())
        g_json = json.dumps(group_scores, sort_keys=True)
        a_json = json.dumps(answers, sort_keys=True)
        overall_val = round(float(overall_score), 4)
        acc_val = round(float(accuracy_pct), 4)
        sig = self._sign_sjt_attempt(account_id, overall_val, acc_val, g_json, a_json, now)
        with self._connect(self.learner_db_path) as conn:
            cur = conn.execute(
                """
                INSERT INTO sjt_attempts (
                    account_id, overall_score, accuracy_pct, group_scores_json, answers_json, record_hmac, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (account_id, overall_val, acc_val, g_json, a_json, sig, now),
            )
            return {
                "id": cur.lastrowid,
                "overall_score": round(overall_val, 2),
                "accuracy_pct": round(acc_val, 2),
                "group_scores": group_scores,
                "answers": answers,
                "integrity_verified": True,
                "created_at": now,
            }

    def list_sjt_attempts(self, account_id: int, limit: int = 20) -> List[Dict]:
        with self._connect(self.learner_db_path) as conn:
            rows = conn.execute(
                """
                SELECT id, overall_score, accuracy_pct, group_scores_json, answers_json, record_hmac, created_at
                FROM sjt_attempts
                WHERE account_id = ?
                ORDER BY id DESC
                LIMIT ?
                """,
                (int(account_id), int(limit)),
            ).fetchall()
            out = []
            for r in rows:
                d = dict(r)
                g_raw = d.pop("group_scores_json")
                a_raw = d.pop("answers_json")
                rec_hmac = d.pop("record_hmac", "") or ""
                expected = self._sign_sjt_attempt(
                    account_id,
                    d["overall_score"],
                    d["accuracy_pct"],
                    g_raw,
                    a_raw,
                    d["created_at"],
                )
                d["group_scores"] = json.loads(g_raw)
                d["answers"] = json.loads(a_raw)
                d["overall_score"] = round(float(d["overall_score"]), 2)
                d["accuracy_pct"] = round(float(d["accuracy_pct"]), 2)
                d["integrity_verified"] = bool(rec_hmac) and hmac.compare_digest(rec_hmac, expected)
                out.append(d)
            return out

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
