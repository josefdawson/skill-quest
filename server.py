import json
import os
import sqlite3
import hashlib
import secrets
import mimetypes
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
from datetime import datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
PUBLIC = os.path.join(ROOT, "public")
DB_PATH = os.path.join(ROOT, "skillquest.db")
PORT = int(os.environ.get("PORT", "5173"))


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_db()
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE COLLATE NOCASE,
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS sessions (
            token TEXT PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS progress (
            user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            skill_id TEXT NOT NULL,
            lesson_id TEXT NOT NULL,
            xp INTEGER NOT NULL,
            completed_at TEXT NOT NULL,
            PRIMARY KEY (user_id, skill_id, lesson_id)
        );
        CREATE INDEX IF NOT EXISTS idx_progress_skill ON progress(skill_id);
        CREATE INDEX IF NOT EXISTS idx_progress_user ON progress(user_id);
        """
    )
    conn.commit()
    seed_demo_users(conn)
    conn.close()


def hash_password(password, salt=None):
    if salt is None:
        salt = secrets.token_hex(16)
    h = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 120000).hex()
    return h, salt


def verify_password(password, salt, expected):
    h, _ = hash_password(password, salt)
    return secrets.compare_digest(h, expected)


def now_iso():
    return datetime.utcnow().isoformat() + "Z"


DEMO_USERS = [
    ("Ava", "demo123"),
    ("Liam", "demo123"),
    ("Noah", "demo123"),
    ("Mia", "demo123"),
    ("Zoe", "demo123"),
]

# Seeded progress so leaderboard feels alive
DEMO_PROGRESS = {
    "Ava": [("web-dev", "html-basics", 80), ("web-dev", "css-basics", 100), ("web-dev", "flexbox", 120), ("web-dev", "js-basics", 120), ("spanish", "greetings", 60), ("spanish", "numbers", 80)],
    "Liam": [("web-dev", "html-basics", 80), ("web-dev", "css-basics", 100), ("web-dev", "flexbox", 120), ("guitar", "open-chords", 80), ("guitar", "strumming", 100), ("guitar", "scales", 140)],
    "Noah": [("python", "variables", 80), ("python", "loops", 100), ("python", "functions", 120), ("python", "data-structures", 140), ("web-dev", "html-basics", 80)],
    "Mia": [("spanish", "greetings", 60), ("spanish", "numbers", 80), ("spanish", "phrases", 100), ("spanish", "food", 120), ("spanish", "travel", 140), ("cooking", "knife-skills", 80)],
    "Zoe": [("cooking", "knife-skills", 80), ("cooking", "sauces", 100), ("cooking", "pasta", 120), ("guitar", "open-chords", 80)],
}


def seed_demo_users(conn):
    for username, password in DEMO_USERS:
        row = conn.execute("SELECT id FROM users WHERE username = ?", (username,)).fetchone()
        if row:
            continue
        pw_hash, salt = hash_password(password)
        cur = conn.execute(
            "INSERT INTO users (username, password_hash, salt, created_at) VALUES (?, ?, ?, ?)",
            (username, pw_hash, salt, now_iso()),
        )
        user_id = cur.lastrowid
        for skill_id, lesson_id, xp in DEMO_PROGRESS.get(username, []):
            conn.execute(
                "INSERT OR IGNORE INTO progress (user_id, skill_id, lesson_id, xp, completed_at) VALUES (?, ?, ?, ?, ?)",
                (user_id, skill_id, lesson_id, xp, now_iso()),
            )
    conn.commit()


class Handler(BaseHTTPRequestHandler):
    server_version = "SkillQuest/1.0"

    def log_message(self, fmt, *args):
        # keep console tidy
        print(f"[{self.log_date_time_string()}] {self.address_string()} {fmt % args}")

    def _read_json(self):
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length) if length else b""
        if not raw:
            return {}
        try:
            return json.loads(raw.decode("utf-8"))
        except Exception:
            return None

    def _send_json(self, status, data, headers=None):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        if headers:
            for k, v in headers.items():
                self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def _parse_cookies(self):
        cookie_header = self.headers.get("Cookie", "")
        cookies = {}
        for part in cookie_header.split(";"):
            part = part.strip()
            if not part or "=" not in part:
                continue
            k, v = part.split("=", 1)
            cookies[k.strip()] = v.strip()
        return cookies

    def _current_user(self, conn):
        token = self._parse_cookies().get("session")
        if not token:
            return None
        row = conn.execute(
            """
            SELECT users.id, users.username
            FROM sessions JOIN users ON users.id = sessions.user_id
            WHERE sessions.token = ?
            """,
            (token,),
        ).fetchone()
        return dict(row) if row else None

    def _set_session_cookie(self, token):
        # HttpOnly session cookie; SameSite=Lax for local dev
        return {"Set-Cookie": f"session={token}; Path=/; HttpOnly; SameSite=Lax"}

    def _clear_session_cookie(self):
        return {"Set-Cookie": "session=; Path=/; HttpOnly; SameSite=Lax; Max-Age=0"}

    def _serve_static(self, path):
        # default to index.html
        if path == "/":
            path = "/index.html"
        # prevent traversal
        safe = os.path.normpath(os.path.join(PUBLIC, path.lstrip("/")))
        if not safe.startswith(os.path.normpath(PUBLIC)):
            self._send_json(403, {"error": "Forbidden"})
            return
        if os.path.isdir(safe):
            safe = os.path.join(safe, "index.html")
        if not os.path.exists(safe):
            # SPA fallback
            safe = os.path.join(PUBLIC, "index.html")
            if not os.path.exists(safe):
                self._send_json(404, {"error": "Not found"})
                return
        ctype, _ = mimetypes.guess_type(safe)
        if ctype is None:
            ctype = "application/octet-stream"
        # ensure utf-8 for text types
        if ctype.startswith("text/") or ctype in ("application/javascript", "application/json", "image/svg+xml"):
            ctype = ctype + "; charset=utf-8"
        with open(safe, "rb") as f:
            body = f.read()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        # no aggressive caching for dev
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        if path.startswith("/api/"):
            self.handle_api_get(parsed)
        else:
            self._serve_static(path)

    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path.startswith("/api/"):
            self.handle_api_post(parsed)
        else:
            self._send_json(404, {"error": "Not found"})

    def handle_api_get(self, parsed):
        path = parsed.path
        qs = parse_qs(parsed.query)
        conn = get_db()
        try:
            user = self._current_user(conn)
            if path == "/api/me":
                if not user:
                    return self._send_json(200, {"user": None})
                stats = self._user_stats(conn, user["id"])
                return self._send_json(200, {"user": {**user, **stats}})

            if path == "/api/leaderboard":
                skill_id = (qs.get("skill") or ["all"])[0]
                board = self._leaderboard(conn, skill_id)
                return self._send_json(200, {"skill": skill_id, "leaderboard": board, "me": user})

            if path == "/api/progress":
                if not user:
                    return self._send_json(401, {"error": "Not logged in"})
                skill_id = (qs.get("skill") or [None])[0]
                rows = self._progress_rows(conn, user["id"], skill_id)
                return self._send_json(200, {"progress": rows})

            if path == "/api/skills":
                # skills are static on frontend, but endpoint is handy
                return self._send_json(200, {"ok": True})

            return self._send_json(404, {"error": "Not found"})
        finally:
            conn.close()

    def handle_api_post(self, parsed):
        path = parsed.path
        data = self._read_json()
        if data is None:
            return self._send_json(400, {"error": "Invalid JSON"})
        conn = get_db()
        try:
            if path == "/api/register":
                return self._register(conn, data)
            if path == "/api/login":
                return self._login(conn, data)
            if path == "/api/logout":
                return self._logout(conn)
            if path == "/api/complete":
                return self._complete(conn, data)
            if path == "/api/delete-account":
                return self._delete_account(conn, data)
            return self._send_json(404, {"error": "Not found"})
        finally:
            conn.close()

    def _register(self, conn, data):
        username = (data.get("username") or "").strip()
        password = data.get("password") or ""
        if len(username) < 3 or len(username) > 20:
            return self._send_json(400, {"error": "Username must be 3-20 characters."})
        if not all(c.isalnum() or c in ("_", "-") for c in username):
            return self._send_json(400, {"error": "Username can use letters, numbers, _ and -."})
        if len(password) < 6:
            return self._send_json(400, {"error": "Password must be at least 6 characters."})
        exists = conn.execute("SELECT id FROM users WHERE username = ?", (username,)).fetchone()
        if exists:
            return self._send_json(409, {"error": "That username is already taken."})
        pw_hash, salt = hash_password(password)
        cur = conn.execute(
            "INSERT INTO users (username, password_hash, salt, created_at) VALUES (?, ?, ?, ?)",
            (username, pw_hash, salt, now_iso()),
        )
        user_id = cur.lastrowid
        token = secrets.token_hex(32)
        conn.execute("INSERT INTO sessions (token, user_id, created_at) VALUES (?, ?, ?)", (token, user_id, now_iso()))
        conn.commit()
        stats = self._user_stats(conn, user_id)
        return self._send_json(200, {"user": {"id": user_id, "username": username, **stats}}, headers=self._set_session_cookie(token))

    def _login(self, conn, data):
        username = (data.get("username") or "").strip()
        password = data.get("password") or ""
        row = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        if not row or not verify_password(password, row["salt"], row["password_hash"]):
            return self._send_json(401, {"error": "Invalid username or password."})
        token = secrets.token_hex(32)
        conn.execute("INSERT INTO sessions (token, user_id, created_at) VALUES (?, ?, ?)", (token, row["id"], now_iso()))
        conn.commit()
        stats = self._user_stats(conn, row["id"])
        return self._send_json(200, {"user": {"id": row["id"], "username": row["username"], **stats}}, headers=self._set_session_cookie(token))

    def _logout(self, conn):
        token = self._parse_cookies().get("session")
        if token:
            conn.execute("DELETE FROM sessions WHERE token = ?", (token,))
            conn.commit()
        return self._send_json(200, {"ok": True}, headers=self._clear_session_cookie())

    def _delete_account(self, conn, data):
        user = self._current_user(conn)
        if not user:
            return self._send_json(401, {"error": "Not logged in."})
        password = data.get("password") or ""
        row = conn.execute("SELECT * FROM users WHERE id = ?", (user["id"],)).fetchone()
        if not row or not verify_password(password, row["salt"], row["password_hash"]):
            return self._send_json(401, {"error": "Password is incorrect."})
        conn.execute("DELETE FROM sessions WHERE user_id = ?", (user["id"],))
        conn.execute("DELETE FROM progress WHERE user_id = ?", (user["id"],))
        conn.execute("DELETE FROM users WHERE id = ?", (user["id"],))
        conn.commit()
        return self._send_json(200, {"ok": True}, headers=self._clear_session_cookie())

    def _complete(self, conn, data):
        user = self._current_user(conn)
        if not user:
            return self._send_json(401, {"error": "Please log in to save your progress."})
        skill_id = (data.get("skill") or "").strip()
        lesson_id = (data.get("lessonId") or "").strip()
        xp = int(data.get("xp") or 0)
        if not skill_id or not lesson_id or xp <= 0 or xp > 500:
            return self._send_json(400, {"error": "Invalid completion payload."})
        # only award once per lesson
        existing = conn.execute(
            "SELECT xp FROM progress WHERE user_id = ? AND skill_id = ? AND lesson_id = ?",
            (user["id"], skill_id, lesson_id),
        ).fetchone()
        awarded = 0
        if not existing:
            conn.execute(
                "INSERT INTO progress (user_id, skill_id, lesson_id, xp, completed_at) VALUES (?, ?, ?, ?, ?)",
                (user["id"], skill_id, lesson_id, xp, now_iso()),
            )
            conn.commit()
            awarded = xp
        stats = self._user_stats(conn, user["id"])
        skill_stats = self._user_skill_stats(conn, user["id"], skill_id)
        return self._send_json(200, {"ok": True, "awarded": awarded, "alreadyCompleted": existing is not None, "stats": stats, "skillStats": skill_stats})

    def _user_stats(self, conn, user_id):
        row = conn.execute(
            "SELECT COALESCE(SUM(xp), 0) as total_xp, COUNT(*) as lessons_completed FROM progress WHERE user_id = ?",
            (user_id,),
        ).fetchone()
        total_xp = int(row["total_xp"])
        lessons_completed = int(row["lessons_completed"])
        level = 1 + total_xp // 250
        return {"totalXp": total_xp, "lessonsCompleted": lessons_completed, "level": level}

    def _user_skill_stats(self, conn, user_id, skill_id):
        row = conn.execute(
            "SELECT COALESCE(SUM(xp), 0) as xp, COUNT(*) as lessons_completed FROM progress WHERE user_id = ? AND skill_id = ?",
            (user_id, skill_id),
        ).fetchone()
        xp = int(row["xp"])
        return {"skill": skill_id, "xp": xp, "lessonsCompleted": int(row["lessons_completed"]), "level": 1 + xp // 250}

    def _progress_rows(self, conn, user_id, skill_id):
        if skill_id:
            rows = conn.execute(
                "SELECT skill_id, lesson_id, xp, completed_at FROM progress WHERE user_id = ? AND skill_id = ? ORDER BY completed_at ASC",
                (user_id, skill_id),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT skill_id, lesson_id, xp, completed_at FROM progress WHERE user_id = ? ORDER BY completed_at ASC",
                (user_id,),
            ).fetchall()
        return [dict(r) for r in rows]

    def _leaderboard(self, conn, skill_id):
        if skill_id and skill_id != "all":
            rows = conn.execute(
                """
                SELECT u.id as user_id, u.username, COALESCE(SUM(p.xp), 0) as xp, COUNT(p.lesson_id) as lessons_completed
                FROM users u
                LEFT JOIN progress p ON p.user_id = u.id AND p.skill_id = ?
                GROUP BY u.id
                HAVING xp > 0
                ORDER BY xp DESC, lessons_completed DESC, u.username ASC
                LIMIT 20
                """,
                (skill_id,),
            ).fetchall()
        else:
            rows = conn.execute(
                """
                SELECT u.id as user_id, u.username, COALESCE(SUM(p.xp), 0) as xp, COUNT(p.lesson_id) as lessons_completed
                FROM users u
                LEFT JOIN progress p ON p.user_id = u.id
                GROUP BY u.id
                HAVING xp > 0
                ORDER BY xp DESC, lessons_completed DESC, u.username ASC
                LIMIT 20
                """,
            ).fetchall()
        board = []
        for i, r in enumerate(rows, start=1):
            xp = int(r["xp"])
            board.append({
                "rank": i,
                "userId": r["user_id"],
                "username": r["username"],
                "xp": xp,
                "lessonsCompleted": int(r["lessons_completed"]),
                "level": 1 + xp // 250,
            })
        return board


def run():
    init_db()
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print(f"SkillQuest running at http://127.0.0.1:{PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    run()
