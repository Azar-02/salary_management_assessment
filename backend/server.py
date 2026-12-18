"""Small dependency-free JSON API and production static-file server."""
from __future__ import annotations

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
from urllib.parse import parse_qs, unquote, urlparse

from backend import salary_domain as domain

ROOT = Path(__file__).parent
DIST = ROOT.parent / "frontend" / "dist"


class Handler(BaseHTTPRequestHandler):
    server_version = "ACMEComp/1.0"

    def send_json(self, status: int, payload: object) -> None:
        data = json.dumps(payload, separators=(",", ":")).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def read_json(self) -> dict:
        length = min(int(self.headers.get("Content-Length", "0")), 10_000)
        data = json.loads(self.rfile.read(length) or b"{}")
        if not isinstance(data, dict):
            raise ValueError("Request body must be a JSON object")
        return data

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        query = parse_qs(parsed.query)
        path = unquote(parsed.path)
        if path == "/api/health":
            return self.send_json(200, {"status": "ok"})
        if path == "/api/summary":
            return self.send_json(200, domain.summary())
        if path == "/api/employees":
            try:
                payload = domain.employee_page(
                    search=query.get("search", [""])[0],
                    country=query.get("country", [""])[0],
                    department=query.get("department", [""])[0],
                    status=query.get("status", [""])[0],
                    page=query.get("page", [1])[0],
                    page_size=query.get("page_size", [25])[0],
                )
            except (ValueError, TypeError):
                return self.send_json(400, {"error": "Page and page size must be integers"})
            return self.send_json(200, payload)
        match = re.fullmatch(r"/api/employees/(\d+)", path)
        if match:
            employee = domain.get_employee(domain.DB_PATH, int(match.group(1)))
            if employee is None:
                return self.send_json(404, {"error": "Employee not found"})
            return self.send_json(200, employee)
        self.serve_static(path)

    def do_POST(self) -> None:
        path = urlparse(self.path).path
        if path == "/api/employees":
            try:
                body = self.read_json()
                employee = domain.create_employee(domain.DB_PATH, body.get("full_name"), body.get("email"), body.get("country"), body.get("department"), body.get("annual_amount"), body.get("currency"), body.get("effective_date"))
            except json.JSONDecodeError:
                return self.send_json(400, {"error": "Request body must be valid JSON"})
            except ValueError as exc:
                return self.send_json(400, {"error": str(exc)})
            return self.send_json(201, employee)
        match = re.fullmatch(r"/api/employees/(\d+)/salary", path)
        if not match:
            return self.send_json(404, {"error": "Route not found"})
        try:
            body = self.read_json()
            change = domain.add_salary_change(domain.DB_PATH, int(match.group(1)), body.get("annual_amount"), body.get("currency"), body.get("effective_date"))
        except json.JSONDecodeError:
            return self.send_json(400, {"error": "Request body must be valid JSON"})
        except ValueError as exc:
            return self.send_json(400, {"error": str(exc)})
        except LookupError as exc:
            return self.send_json(404, {"error": str(exc)})
        return self.send_json(201, change)

    def serve_static(self, path: str) -> None:
        if not DIST.exists():
            return self.send_json(404, {"error": "Frontend build not found. Run npm run build."})
        relative = "index.html" if path in ("", "/") else path.lstrip("/")
        target = (DIST / relative).resolve()
        if DIST.resolve() not in target.parents and target != DIST.resolve():
            return self.send_json(404, {"error": "Not found"})
        if not target.is_file():
            target = DIST / "index.html"
        if not target.is_file():
            return self.send_json(404, {"error": "Not found"})
        content_type = {".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".svg": "image/svg+xml", ".png": "image/png"}.get(target.suffix, "application/octet-stream")
        data = target.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, fmt: str, *args: object) -> None:
        print(f"[{self.log_date_time_string()}] {self.address_string()} {fmt % args}")


def main() -> None:
    domain.DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    domain.initialize()
    created = domain.seed_employees()
    print(f"Salary management ready with {created:,} synthetic employees")
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", "8000"))
    ThreadingHTTPServer((host, port), Handler).serve_forever()


if __name__ == "__main__":
    main()
