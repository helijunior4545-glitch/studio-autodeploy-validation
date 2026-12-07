"""Read-only HTTP/SQL acceptance probe for LojasNova Studio."""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

import psycopg


def database_ready():
    dsn = os.environ.get("DATABASE_URL")
    if not dsn:
        return False, "database_url_missing"
    try:
        with psycopg.connect(dsn, connect_timeout=3,
                             options="-c statement_timeout=2000") as conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT 1")
                return cursor.fetchone() == (1,), "query_completed"
    except (psycopg.Error, ValueError, TypeError):
        return False, "database_unavailable"


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/health/live":
            status, body = 200, {"status": "ok"}
        elif path in ("/", "/health/ready"):
            ready, code = database_ready()
            status = 200 if ready else 503
            body = {"service": "studio-autodeploy-validation",
                    "status": "ok" if ready else "unavailable",
                    "postgresql_verified": ready, "check": code}
        else:
            status, body = 404, {"status": "not_found"}
        data = json.dumps(body).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", int(os.environ.get("PORT", "8000"))),
                        Handler).serve_forever()
