"""Unit tests cho Desktop App launcher và các endpoint PWA."""

import json
import os
import sys
import unittest
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.desktop_app import find_free_port, start_embedded_server


class TestDesktopAndPWA(unittest.TestCase):
    def test_embedded_desktop_server_and_pwa_assets(self):
        port = find_free_port(0)
        srv = start_embedded_server(port)
        base = f"http://127.0.0.1:{port}"
        try:
            with urllib.request.urlopen(base + "/manifest.webmanifest") as r:
                self.assertEqual(r.status, 200)
                manifest = json.loads(r.read().decode("utf-8"))
                self.assertEqual(manifest["display"], "standalone")
            with urllib.request.urlopen(base + "/sw.js") as r:
                self.assertEqual(r.status, 200)
                self.assertIn("CACHE_NAME", r.read().decode("utf-8"))
            with urllib.request.urlopen(base + "/icon.svg") as r:
                self.assertEqual(r.status, 200)
                self.assertIn("<svg", r.read().decode("utf-8"))
            for role, scores in [
                ("he_admin", [4.0, 3.8, 2.5, 3.2, 4.3]),
                ("teacher", [3.8, 3.6, 2.7, 3.8, 2.9, 1.8]),
            ]:
                req = urllib.request.Request(
                    base + "/api/predict",
                    data=json.dumps({"role": role, "scores": scores}).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                )
                with urllib.request.urlopen(req) as r:
                    self.assertEqual(r.status, 200)
                    payload = json.loads(r.read().decode("utf-8"))
                    self.assertIn("prediction", payload)
                    self.assertIn("advice", payload)
        finally:
            srv.shutdown()
            srv.server_close()


if __name__ == "__main__":
    unittest.main()
