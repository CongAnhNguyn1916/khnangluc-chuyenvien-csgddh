import os
import sys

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


def create_fastapi_app(storage_dir: str = None):
    from fastapi import FastAPI, Request
    from fastapi.responses import JSONResponse

    store = DualPortalStore(storage_dir or os.path.join(PROJ_ROOT, "storage"))
    api = FastAPI(title="HE Competency Framework API", version="3.1.0")

    def _admin_user(request: Request):
        return store.get_user_by_token("admin", request.cookies.get("admin_session"))

    def _learner_user(request: Request):
        return store.get_user_by_token("learner", request.cookies.get("learner_session"))

    @api.get("/healthz")
    def healthz():
        status, payload = build_health_payload(store)
        return JSONResponse(payload, status_code=status)

    @api.get("/api/learner/learning-plan")
    def get_plan(request: Request):
        status, payload = handle_get_learning_plan(store, _learner_user(request))
        return JSONResponse(payload, status_code=status)

    @api.post("/api/learner/learning-plan/generate")
    async def generate_plan(request: Request):
        data = await request.json()
        status, payload = handle_generate_learning_plan(store, _learner_user(request), data)
        return JSONResponse(payload, status_code=status)

    @api.post("/api/learner/learning-plan/update")
    async def update_plan(request: Request):
        data = await request.json()
        status, payload = handle_update_learning_plan(store, _learner_user(request), data)
        return JSONResponse(payload, status_code=status)

    @api.get("/api/learner/sjt")
    def get_sjt(request: Request):
        status, payload = handle_get_sjt(store, _learner_user(request))
        return JSONResponse(payload, status_code=status)

    @api.post("/api/learner/sjt/submit")
    async def submit_sjt(request: Request):
        data = await request.json()
        status, payload = handle_submit_sjt(store, _learner_user(request), data)
        return JSONResponse(payload, status_code=status)

    @api.get("/api/admin/learning-plans")
    def admin_list_plans(request: Request):
        status, payload = handle_admin_list_learning_plans(store, _admin_user(request))
        return JSONResponse(payload, status_code=status)

    @api.post("/api/admin/learning-plans/review")
    async def admin_review_plan(request: Request):
        data = await request.json()
        status, payload = handle_admin_review_learning_plan(store, _admin_user(request), data)
        return JSONResponse(payload, status_code=status)

    return api
