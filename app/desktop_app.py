#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Trình khởi chạy Ứng dụng Desktop (Offline Desktop App Launcher).
- Tự động khởi động backend SQLite + API tại cổng trống trên localhost.
- Ưu tiên mở bằng cửa sổ ứng dụng gốc (pywebview nếu đã cài, hoặc Chrome/Edge --app),
  nếu không có thì mở trực tiếp qua trình duyệt mặc định của hệ thống.
Chạy:
  python3 app/desktop_app.py              # Mở trang chọn cổng
  python3 app/desktop_app.py --portal admin
  python3 app/desktop_app.py --portal hocvien
"""

import argparse
import os
import shutil
import socket
import subprocess
import sys
import threading
import webbrowser
from http.server import HTTPServer

PROJ_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJ_ROOT not in sys.path:
    sys.path.insert(0, PROJ_ROOT)

from app.server import CompetencyAppHandler


def find_free_port(preferred: int = 8085) -> int:
    if preferred > 0:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            if s.connect_ex(("127.0.0.1", preferred)) != 0:
                return preferred
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def start_embedded_server(port: int) -> HTTPServer:
    server = HTTPServer(("127.0.0.1", port), CompetencyAppHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server


def launch_ui(url: str, title: str):
    # 1. Nếu có pywebview -> mở cửa sổ desktop gốc (không cần trình duyệt)
    try:
        import webview  # type: ignore

        webview.create_window(title, url, width=1320, height=840, min_size=(380, 640))
        webview.start()
        return
    except ImportError:
        pass

    # 2. Nếu có Chrome / Chromium / Edge -> mở chế độ --app (cửa sổ phần mềm không thanh URL)
    for bin_name in ("google-chrome", "chromium", "chromium-browser", "microsoft-edge"):
        exe = shutil.which(bin_name)
        if exe:
            subprocess.Popen([exe, f"--app={url}", "--window-size=1320,840"])
            return

    # 3. Fallback: mở bằng trình duyệt mặc định (Firefox / Safari / Edge)
    webbrowser.open(url)


def main():
    parser = argparse.ArgumentParser(description="Khởi chạy Ứng dụng Năng lực CSGD ĐH")
    parser.add_argument("--portal", choices=["home", "admin", "hocvien"], default="home")
    parser.add_argument("--port", type=int, default=8085)
    args = parser.parse_args()

    port = find_free_port(args.port)
    server = start_embedded_server(port)
    route = "/" if args.portal == "home" else f"/{args.portal}"
    url = f"http://127.0.0.1:{port}{route}"
    print(f"Ứng dụng đang chạy tại: {url} (Nhấn Ctrl+C để thoát)")
    launch_ui(url, "Hệ thống Đánh giá Năng lực CSGD ĐH")

    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        print("\nĐang tắt ứng dụng...")
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    main()
