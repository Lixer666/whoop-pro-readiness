import os
import sys
import glob
import json
import sqlite3
from http.server import HTTPServer, SimpleHTTPRequestHandler
import urllib.parse
from datetime import datetime

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from time_series_engine import WhoopTimeSeriesEngine
from comprehensive_engine import compute_all_metrics

DEFAULT_DB_PATH = "/home/lixer/.gemini/antigravity/brain/ab17f224-5523-4627-8122-ee4d50c842ac/.user_uploaded/media_1794558382268_db1292d8.db"

def find_active_db():
    # If there is a synchronized db in a custom folder, prefer it
    gb_export_candidates = [
        "/storage/emulated/0/Download/Gadgetbridge.db",
        "/storage/emulated/0/Documents/Gadgetbridge.db",
        "/storage/emulated/0/Android/data/nodomain.freeyourgadget.gadgetbridge/files/Gadgetbridge.db",
        os.path.expanduser("~/storage/downloads/Gadgetbridge.db"),
        os.path.expanduser("~/downloads/Gadgetbridge.db"),
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "Gadgetbridge.db"),
        DEFAULT_DB_PATH
    ]
    for p in gb_export_candidates:
        if os.path.isfile(p):
            return p
    return DEFAULT_DB_PATH

class MobileAppAPIHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        query = urllib.parse.parse_qs(parsed.query)

        if path == "/api/status":
            db = find_active_db()
            mtime = os.path.getmtime(db) if os.path.exists(db) else 0
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(json.dumps({
                "status": "online",
                "active_db": db,
                "db_modified": datetime.fromtimestamp(mtime).strftime("%Y-%m-%d %H:%M:%S") if mtime else None
            }).encode("utf-8"))
            return

        elif path == "/api/data":
            db = find_active_db()
            engine = WhoopTimeSeriesEngine(db)
            full_metrics = compute_all_metrics(db)
            history = engine.process_all_history()

            combined = {
                "latest": full_metrics,
                "history": history
            }

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(json.dumps(combined).encode("utf-8"))
            return

        # Serve static files (PWA HTML, manifest, icons)
        return super().do_GET()

def run_server(port=8080):
    web_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(web_dir)
    server_address = ("0.0.0.0", port)
    httpd = HTTPServer(server_address, MobileAppAPIHandler)
    print(f"WHOOP Mobile PWA Server running on port {port}...")
    print(f"Open in mobile browser: http://localhost:{port} or on local network http://<phone-ip>:{port}")
    httpd.serve_forever()

if __name__ == "__main__":
    run_server(8080)
