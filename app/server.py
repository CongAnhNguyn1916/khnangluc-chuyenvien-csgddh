import json
import os
import sys
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

import yaml

PROJ_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJ_ROOT not in sys.path:
    sys.path.insert(0, PROJ_ROOT)

from app.auth_store import DualPortalStore
from app.routes import (
    build_health_payload,
    handle_admin_list_learning_plans,
    handle_admin_review_learning_plan,
    handle_generate_learning_plan,
    handle_get_learning_plan,
    handle_get_sjt,
    handle_submit_sjt,
    handle_update_learning_plan,
)
from src.advisor import advise_he_staff, advise_semester_trend, advise_teacher_or_student
from src.classifier import predict_competency_class

MODEL_PATH = os.path.join(PROJ_ROOT, "models", "trained_competency_model.json")
ROLES_PATH = os.path.join(PROJ_ROOT, "configs", "job_role_profiles.yaml")
HOME_PATH = os.path.join(PROJ_ROOT, "web_prototype", "portal_home.html")
ADMIN_PATH = os.path.join(PROJ_ROOT, "web_prototype", "admin.html")
LEARNER_PATH = os.path.join(PROJ_ROOT, "web_prototype", "learner.html")
MANIFEST_PATH = os.path.join(PROJ_ROOT, "web_prototype", "manifest.webmanifest")
SW_PATH = os.path.join(PROJ_ROOT, "web_prototype", "sw.js")
ICON_PATH = os.path.join(PROJ_ROOT, "web_prototype", "icon.svg")

STORE = DualPortalStore(os.path.join(PROJ_ROOT, "storage"))


def load_model():
    with open(MODEL_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def load_roles():
    with open(ROLES_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


class CompetencyAppHandler(BaseHTTPRequestHandler):
    def _send_file(self, file_path: str, content_type: str):
        with open(file_path, "rb") as f:
            data = f.read()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _send_html(self, file_path: str):
        self._send_file(file_path, "text/html; charset=utf-8")

    def _send_json(self, payload: dict, status: int = 200, set_cookie: str = None):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        if set_cookie:
            self.send_header("Set-Cookie", set_cookie)
        self.end_headers()
        self.wfile.write(body)

    def _get_cookie(self, name: str):
        raw = self.headers.get("Cookie", "")
        if not raw:
            return None
        c = SimpleCookie()
        c.load(raw)
        return c[name].value if name in c else None

    def _read_json_body(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length).decode("utf-8") if length > 0 else "{}"
        return json.loads(raw)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/healthz":
            status, payload = build_health_payload(STORE)
            self._send_json(payload, status=status)
        elif path in ("/", "/index.html"):
            self._send_html(HOME_PATH)
        elif path in ("/admin", "/admin/"):
            self._send_html(ADMIN_PATH)
        elif path in ("/hocvien", "/hocvien/"):
            self._send_html(LEARNER_PATH)
        elif path == "/manifest.webmanifest":
            self._send_file(MANIFEST_PATH, "application/manifest+json; charset=utf-8")
        elif path == "/sw.js":
            self._send_file(SW_PATH, "application/javascript; charset=utf-8")
        elif path == "/icon.svg":
            self._send_file(ICON_PATH, "image/svg+xml")
        elif path == "/api/model":
            self._send_json(load_model())
        elif path == "/api/roles":
            self._send_json(load_roles())
        elif path == "/api/admin/me":
            user = STORE.get_user_by_token("admin", self._get_cookie("admin_session"))
            if not user:
                self._send_json({"error": "Unauthorized"}, status=401)
            else:
                self._send_json({"user": user})
        elif path == "/api/admin/accounts":
            user = STORE.get_user_by_token("admin", self._get_cookie("admin_session"))
            if not user:
                self._send_json({"error": "Unauthorized"}, status=401)
            else:
                self._send_json({
                    "admin_accounts": STORE.list_accounts("admin"),
                    "learner_accounts": STORE.list_accounts("learner"),
                })
        elif path == "/api/admin/analytics":
            user = STORE.get_user_by_token("admin", self._get_cookie("admin_session"))
            if not user:
                self._send_json({"error": "Unauthorized"}, status=401)
            else:
                analytics = STORE.get_live_unit_analytics(min_group_size=5)
                analytics["appeals"] = STORE.list_appeals(limit=20)
                self._send_json(analytics)
        elif path == "/api/admin/learning-plans":
            user = STORE.get_user_by_token("admin", self._get_cookie("admin_session"))
            status, payload = handle_admin_list_learning_plans(STORE, user)
            self._send_json(payload, status=status)
        elif path == "/api/learner/me":
            user = STORE.get_user_by_token("learner", self._get_cookie("learner_session"))
            if not user:
                self._send_json({"error": "Unauthorized"}, status=401)
            else:
                self._send_json({"user": user})
        elif path == "/api/learner/assessments":
            user = STORE.get_user_by_token("learner", self._get_cookie("learner_session"))
            if not user:
                self._send_json({"error": "Unauthorized"}, status=401)
            else:
                qs = parse_qs(urlparse(self.path).query)
                ptype = qs.get("period_type", [None])[0]
                if ptype not in ("semester", "month"):
                    ptype = None
                items = STORE.list_learner_assessments(user["id"], period_type=ptype)
                trend_advice = advise_semester_trend(list(reversed(items)), user.get("role_type", ""))
                self._send_json({
                    "items": items,
                    "trend_advice": trend_advice,
                    "vault_integrity": STORE.verify_learner_vault_integrity(user["id"]),
                })
        elif path == "/api/learner/learning-plan":
            user = STORE.get_user_by_token("learner", self._get_cookie("learner_session"))
            status, payload = handle_get_learning_plan(STORE, user)
            self._send_json(payload, status=status)
        elif path == "/api/learner/sjt":
            user = STORE.get_user_by_token("learner", self._get_cookie("learner_session"))
            status, payload = handle_get_sjt(STORE, user)
            self._send_json(payload, status=status)
        else:
            self._send_json({"error": "Not found"}, status=404)

    def do_POST(self):
        path = urlparse(self.path).path
        data = self._read_json_body()

        if path == "/api/admin/login":
            auth = STORE.authenticate("admin", data.get("username", ""), data.get("password", ""))
            if not auth:
                self._send_json({"error": "Sai tên đăng nhập hoặc mật khẩu Quản trị."}, status=401)
            else:
                cookie = f"admin_session={auth['token']}; Path=/; HttpOnly; SameSite=Lax"
                self._send_json({"user": auth["user"]}, set_cookie=cookie)
        elif path == "/api/admin/logout":
            STORE.logout("admin", self._get_cookie("admin_session"))
            self._send_json({"ok": True}, set_cookie="admin_session=; Path=/; Max-Age=0; HttpOnly; SameSite=Lax")
        elif path == "/api/admin/accounts":
            user = STORE.get_user_by_token("admin", self._get_cookie("admin_session"))
            if not user:
                self._send_json({"error": "Unauthorized"}, status=401)
                return
            try:
                portal = data.get("portal", "learner")
                acc = STORE.create_account(
                    portal,
                    data.get("username", ""),
                    data.get("full_name", ""),
                    data.get("role_or_type", ""),
                    data.get("unit", ""),
                    data.get("password", ""),
                    tenure_group=data.get("tenure_group", ""),
                    oecd_tier=data.get("oecd_tier", ""),
                )
                self._send_json({"portal": portal, "account": acc}, status=201)
            except ValueError as ex:
                self._send_json({"error": str(ex)}, status=400)
        elif path == "/api/admin/appeals":
            user = STORE.get_user_by_token("admin", self._get_cookie("admin_session"))
            if not user:
                self._send_json({"error": "Unauthorized"}, status=401)
                return
            rec = STORE.save_appeal(data.get("staff_id", ""), user["username"], data.get("note", ""))
            self._send_json({"appeal": rec}, status=201)
        elif path == "/api/admin/backup":
            user = STORE.get_user_by_token("admin", self._get_cookie("admin_session"))
            if not user:
                self._send_json({"error": "Unauthorized"}, status=401)
                return
            self._send_json({"backup": STORE.create_safe_backup()}, status=201)
        elif path == "/api/admin/learning-plans/review":
            user = STORE.get_user_by_token("admin", self._get_cookie("admin_session"))
            status, payload = handle_admin_review_learning_plan(STORE, user, data)
            self._send_json(payload, status=status)
        elif path == "/api/learner/login":
            auth = STORE.authenticate("learner", data.get("username", ""), data.get("password", ""))
            if not auth:
                self._send_json({"error": "Sai tên đăng nhập hoặc mật khẩu Học viên."}, status=401)
            else:
                cookie = f"learner_session={auth['token']}; Path=/; HttpOnly; SameSite=Lax"
                self._send_json({"user": auth["user"]}, set_cookie=cookie)
        elif path == "/api/learner/register":
            try:
                STORE.create_account(
                    "learner",
                    data.get("username", ""),
                    data.get("full_name", ""),
                    data.get("role_type", "Giáo viên"),
                    data.get("unit", ""),
                    data.get("password", ""),
                    tenure_group=data.get("tenure_group", "<3 năm"),
                    oecd_tier=data.get("oecd_tier", "Chuyên viên"),
                )
                auth = STORE.authenticate("learner", data.get("username", ""), data.get("password", ""))
                cookie = f"learner_session={auth['token']}; Path=/; HttpOnly; SameSite=Lax"
                self._send_json({"user": auth["user"]}, status=201, set_cookie=cookie)
            except ValueError as ex:
                self._send_json({"error": str(ex)}, status=400)
        elif path == "/api/learner/logout":
            STORE.logout("learner", self._get_cookie("learner_session"))
            self._send_json({"ok": True}, set_cookie="learner_session=; Path=/; Max-Age=0; HttpOnly; SameSite=Lax")
        elif path == "/api/learner/assessments":
            user = STORE.get_user_by_token("learner", self._get_cookie("learner_session"))
            if not user:
                self._send_json({"error": "Unauthorized"}, status=401)
                return
            ptype = data.get("period_type", "semester")
            rec = STORE.save_learner_assessment(
                user["id"],
                float(data.get("avg_score", 0.0)),
                data.get("rank_label", ""),
                [float(x) for x in data.get("scores", [])],
                term_label=data.get("term_label", "HK2 2026-2027"),
                period_type=ptype,
            )
            filter_ptype = ptype if ptype in ("semester", "month") else None
            items = STORE.list_learner_assessments(user["id"], period_type=filter_ptype)
            trend_advice = advise_semester_trend(list(reversed(items)), user.get("role_type", ""))
            self._send_json({
                "item": rec,
                "trend_advice": trend_advice,
                "vault_integrity": STORE.verify_learner_vault_integrity(user["id"]),
            }, status=201)
        elif path == "/api/learner/learning-plan/generate":
            user = STORE.get_user_by_token("learner", self._get_cookie("learner_session"))
            status, payload = handle_generate_learning_plan(STORE, user, data)
            self._send_json(payload, status=status)
        elif path == "/api/learner/learning-plan/update":
            user = STORE.get_user_by_token("learner", self._get_cookie("learner_session"))
            status, payload = handle_update_learning_plan(STORE, user, data)
            self._send_json(payload, status=status)
        elif path == "/api/learner/sjt/submit":
            user = STORE.get_user_by_token("learner", self._get_cookie("learner_session"))
            status, payload = handle_submit_sjt(STORE, user, data)
            self._send_json(payload, status=status)
        elif path == "/api/predict":
            model = load_model()
            role = data.get("role", "he_admin")
            scores = [float(x) for x in data.get("scores", [])]
            if role == "he_admin":
                pred = predict_competency_class(model["he_admin_model"]["tier_classifier"], scores)
                ahp_w = list(model["ahp_model"]["weights"].values())
                advice = advise_he_staff(scores, ahp_w)
                self._send_json({"prediction": pred, "advice": advice})
            else:
                teacher_model = model.get("digital_competency_3456_appendix_model") or model.get(
                    "digital_competency_3456_model"
                )
                pred = predict_competency_class(teacher_model["level_classifier"], scores)
                advice = advise_teacher_or_student(scores)
                self._send_json({"prediction": pred, "advice": advice})
        else:
            self._send_json({"error": "Not found"}, status=404)


def run(port: int = 8080):
    server = HTTPServer(("0.0.0.0", port), CompetencyAppHandler)
    print(f"Đang chạy Hệ thống Web 2 Cổng Tách biệt tại: http://localhost:{port}")
    server.serve_forever()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8080"))
    if len(sys.argv) >= 3 and sys.argv[1] == "--port":
        port = int(sys.argv[2])
    run(port=port)
