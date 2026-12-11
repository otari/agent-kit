"""Tiny Jira Cloud REST v3 stand-in for tests: one project RUNE with the kit's default statuses."""
import base64, json, sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

FEATURE = ["Backlog", "Ready for agents", "Needs info", "In spec", "Spec review", "Spec approved", "In planning",
           "Plan review", "Plan approved", "In development", "In QA", "Acceptance", "Ready for release", "Released"]
MISSING = set(sys.argv[2].split(",")) if len(sys.argv) > 2 and sys.argv[2] else set()
AUTH = "Basic " + base64.b64encode(b"agents@example.com:secret").decode()

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def send(self, code, body):
        self.send_response(code); self.send_header("Content-Type", "application/json"); self.end_headers()
        self.wfile.write(json.dumps(body).encode())
    def do_GET(self):
        if self.headers.get("Authorization") != AUTH:
            return self.send(401, {"errorMessages": ["unauthorized"]})
        u = urlparse(self.path); q = parse_qs(u.query)
        if u.path == "/rest/api/3/project/search":
            return self.send(200, {"values": [{"key": "OPS", "name": "Operations"}, {"key": "RUNE", "name": "Rune"}]})
        if u.path == "/rest/api/3/project/RUNE":
            return self.send(200, {"key": "RUNE", "name": "Rune"})
        if u.path == "/rest/api/3/project/RUNE/statuses":
            st = [{"name": s} for s in FEATURE if s not in MISSING]
            return self.send(200, [{"name": n, "statuses": st} for n in ("Epic", "Story", "Task", "Bug")])
        if u.path == "/rest/api/3/groups/picker":
            name = q.get("query", [""])[0]
            return self.send(200, {"groups": [{"name": name}] if name in ("product", "tech-leads") else []})
        if u.path == "/rest/api/3/mypermissions":
            perms = q.get("permissions", [""])[0].split(",")
            return self.send(200, {"permissions": {p: {"havePermission": True} for p in perms}})
        return self.send(404, {"errorMessages": ["not found"]})

HTTPServer(("127.0.0.1", int(sys.argv[1])), H).serve_forever()
