#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Web Server & REST API nhẹ (Zero-Dependency) phục vụ Ứng dụng Web 2 Phân hệ.
Chạy lệnh: python3 app/server.py (Mặc định mở tại http://localhost:8080)
"""

import json
import os
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

PROJ_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJ_ROOT not in sys.path:
    sys.path.insert(0, PROJ_ROOT)

from src.advisor import advise_he_staff, advise_teacher_or_student
from src.classifier import predict_competency_class

MODEL_PATH = os.path.join(PROJ_ROOT, "models", "trained_competency_model.json")
WEB_PATH = os.path.join(PROJ_ROOT, "web_prototype", "index.html")


def load_model():
    with open(MODEL_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


class CompetencyAppHandler(BaseHTTPRequestHandler):
    def _send_json(self, payload: dict, status: int = 200):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            with open(WEB_PATH, "rb") as f:
                html = f.read()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html)))
            self.end_headers()
            self.wfile.write(html)
        elif self.path == "/api/model":
            self._send_json(load_model())
        else:
            self._send_json({"error": "Not found"}, status=404)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length).decode("utf-8") if length > 0 else "{}"
        data = json.loads(raw)
        model = load_model()

        if self.path == "/api/predict":
            role = data.get("role", "he_admin")
            scores = [float(x) for x in data.get("scores", [])]
            if role == "he_admin":
                pred = predict_competency_class(model["he_admin_model"]["tier_classifier"], scores)
                ahp_w = list(model["ahp_model"]["weights"].values())
                advice = advise_he_staff(scores, ahp_w)
                self._send_json({"prediction": pred, "advice": advice})
            else:
                pred = predict_competency_class(model["digital_competency_3456_model"]["level_classifier"], scores)
                advice = advise_teacher_or_student(scores)
                self._send_json({"prediction": pred, "advice": advice})
        else:
            self._send_json({"error": "Not found"}, status=404)


def run(port: int = 8080):
    server = HTTPServer(("0.0.0.0", port), CompetencyAppHandler)
    print(f"Đang chạy Hệ thống Web 2 Phân hệ tại: http://localhost:{port}")
    server.serve_forever()


if __name__ == "__main__":
    run()
