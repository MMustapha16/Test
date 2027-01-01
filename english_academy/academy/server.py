import json
import re
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

from . import ai
from .auth import create_token, hash_password, token_digest, verify_password
from .curriculum import LESSONS, PLACEMENT_QUESTIONS, SKILLS, get_lesson
from .db import Database, utc_now
from .engine import (
    add_lesson_vocabulary,
    add_review_item,
    due_reviews,
    evaluate_placement,
    get_bootstrap,
    get_profile,
    get_progress,
    get_settings,
    get_vocabulary,
    lesson_summary,
    record_attempt,
    review_answer,
    save_profile_levels,
    score_reading,
    update_settings,
)


class ApiError(Exception):
    def __init__(self, status, message):
        super().__init__(message)
        self.status = status
        self.message = message


class AcademyApplication:
    def __init__(self, db_path, static_dir):
        self.db = Database(db_path)
        self.static_dir = Path(static_dir).resolve()


class AcademyHandler(BaseHTTPRequestHandler):
    server_version = "EnglishAcademy/1.0"

    @property
    def application(self):
        return self.server.application

    def do_GET(self):
        self.handle_request()

    def do_POST(self):
        self.handle_request()

    def do_PUT(self):
        self.handle_request()

    def handle_request(self):
        parsed = urlparse(self.path)
        try:
            if parsed.path.startswith("/api/"):
                self.handle_api(parsed.path)
            else:
                self.serve_static(parsed.path)
        except ApiError as error:
            self.send_json(error.status, {"error": error.message})
        except Exception:
            self.send_json(500, {"error": "Erreur interne du serveur"})

    def read_json(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            raise ApiError(400, "Longueur de requête invalide")
        if length > 1000000:
            raise ApiError(413, "Requête trop volumineuse")
        try:
            data = json.loads(self.rfile.read(length) or b"{}")
        except (ValueError, UnicodeDecodeError):
            raise ApiError(400, "JSON invalide")
        if not isinstance(data, dict):
            raise ApiError(400, "Un objet JSON est attendu")
        return data

    def send_json(self, status, payload, cookie=None):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "no-referrer")
        if cookie:
            self.send_header("Set-Cookie", cookie)
        self.end_headers()
        self.wfile.write(body)

    def serve_static(self, path):
        if path in ("/", "/index.html"):
            file_path = self.application.static_dir / "index.html"
        elif path.startswith("/static/"):
            file_path = (self.application.static_dir / path[len("/static/"):]).resolve()
        else:
            raise ApiError(404, "Page introuvable")
        if self.application.static_dir not in file_path.parents or not file_path.is_file():
            raise ApiError(404, "Page introuvable")
        content_types = {
            ".html": "text/html; charset=utf-8",
            ".css": "text/css; charset=utf-8",
            ".js": "application/javascript; charset=utf-8",
            ".json": "application/json; charset=utf-8",
            ".svg": "image/svg+xml"
        }
        body = file_path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_types.get(file_path.suffix, "application/octet-stream"))
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.end_headers()
        self.wfile.write(body)

    def session_token(self):
        cookie = self.headers.get("Cookie", "")
        for part in cookie.split(";"):
            name, separator, value = part.strip().partition("=")
            if separator and name == "ea_session":
                return value
        return None

    def current_user(self):
        token = self.session_token()
        if not token:
            return None
        with self.application.db.connect() as connection:
            row = connection.execute(
                "SELECT users.* FROM users JOIN sessions ON sessions.user_id = users.id WHERE sessions.token_hash = ? AND sessions.expires_at > ?",
                (token_digest(token), utc_now())
            ).fetchone()
            return dict(row) if row else None

    def require_user(self):
        user = self.current_user()
        if user is None:
            raise ApiError(401, "Connexion requise")
        return user

    def create_session(self, user_id):
        token = create_token()
        expires = (datetime.now(timezone.utc) + timedelta(days=30)).isoformat()
        with self.application.db.connect() as connection:
            connection.execute("INSERT INTO sessions (token_hash, user_id, expires_at) VALUES (?, ?, ?)", (token_digest(token), user_id, expires))
        return token

    def session_cookie(self, token):
        return f"ea_session={token}; HttpOnly; SameSite=Lax; Path=/; Max-Age=2592000"

    def clear_cookie(self):
        return "ea_session=; HttpOnly; SameSite=Lax; Path=/; Max-Age=0"

    def public_user(self, user):
        return {"id": user["id"], "email": user["email"], "created_at": user["created_at"]}

    def handle_api(self, path):
        method = self.command
        if path == "/api/health" and method == "GET":
            self.send_json(200, {"status": "ok", "ai_configured": ai.ai_available()})
            return
        if path == "/api/auth/register" and method == "POST":
            self.register()
            return
        if path == "/api/auth/login" and method == "POST":
            self.login()
            return
        if path == "/api/auth/logout" and method == "POST":
            self.logout()
            return
        if path == "/api/me" and method == "GET":
            user = self.require_user()
            self.send_json(200, {"user": self.public_user(user), "profile": get_profile(self.application.db, user["id"]), "settings": get_settings(self.application.db, user["id"])})
            return
        if path == "/api/bootstrap" and method == "GET":
            user = self.require_user()
            self.send_json(200, get_bootstrap(self.application.db, user["id"]))
            return
        if path == "/api/placement/questions" and method == "GET":
            self.require_user()
            questions = [{key: value for key, value in question.items() if key != "answer"} for question in PLACEMENT_QUESTIONS]
            self.send_json(200, {"questions": questions})
            return
        if path == "/api/placement" and method == "POST":
            self.placement()
            return
        if path == "/api/reviews" and method == "GET":
            user = self.require_user()
            self.send_json(200, {"items": due_reviews(self.application.db, user["id"])})
            return
        lesson_get_match = re.fullmatch(r"/api/lessons/([^/]+)", path)
        if lesson_get_match and method == "GET":
            self.require_user()
            lesson = get_lesson(unquote(lesson_get_match.group(1)))
            if lesson is None:
                raise ApiError(404, "Leçon introuvable")
            self.send_json(200, {"lesson": lesson})
            return
        if path == "/api/progress" and method == "GET":
            user = self.require_user()
            self.send_json(200, get_progress(self.application.db, user["id"]))
            return
        if path == "/api/vocabulary" and method == "GET":
            user = self.require_user()
            self.send_json(200, {"items": get_vocabulary(self.application.db, user["id"])})
            return
        if path == "/api/settings" and method == "PUT":
            self.save_settings()
            return
        if path == "/api/coach" and method == "POST":
            self.coach()
            return
        lesson_match = re.fullmatch(r"/api/lessons/([^/]+)/(reading|writing|speaking)", path)
        if lesson_match and method == "POST":
            self.submit_lesson(unquote(lesson_match.group(1)), lesson_match.group(2))
            return
        review_match = re.fullmatch(r"/api/reviews/(\d+)", path)
        if review_match and method == "POST":
            self.submit_review(int(review_match.group(1)))
            return
        raise ApiError(404, "Route introuvable")

    def register(self):
        data = self.read_json()
        email = str(data.get("email", "")).strip().lower()
        password = str(data.get("password", ""))
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            raise ApiError(400, "Adresse e-mail invalide")
        if len(password) < 8:
            raise ApiError(400, "Le mot de passe doit contenir au moins 8 caractères")
        with self.application.db.connect() as connection:
            if connection.execute("SELECT 1 FROM users WHERE email = ?", (email,)).fetchone():
                raise ApiError(409, "Ce compte existe déjà")
            now = utc_now()
            cursor = connection.execute("INSERT INTO users (email, password_hash, created_at) VALUES (?, ?, ?)", (email, hash_password(password), now))
            user_id = cursor.lastrowid
            connection.execute("INSERT INTO profiles (user_id, reading_level, writing_level, speaking_level, general_level, updated_at) VALUES (?, 'A1', 'A1', 'A1', 'A1', ?)", (user_id, now))
            connection.execute("INSERT INTO user_settings (user_id, theme, daily_goal, updated_at) VALUES (?, 'light', 20, ?)", (user_id, now))
        with self.application.db.connect() as connection:
            user = dict(connection.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone())
        token = self.create_session(user_id)
        self.send_json(201, {"user": self.public_user(user), "profile": get_profile(self.application.db, user_id)}, self.session_cookie(token))

    def login(self):
        data = self.read_json()
        email = str(data.get("email", "")).strip().lower()
        password = str(data.get("password", ""))
        with self.application.db.connect() as connection:
            row = connection.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        if row is None or not verify_password(password, row["password_hash"]):
            raise ApiError(401, "E-mail ou mot de passe incorrect")
        user = dict(row)
        token = self.create_session(row["id"])
        self.send_json(200, {"user": self.public_user(user), "profile": get_profile(self.application.db, row["id"])}, self.session_cookie(token))

    def logout(self):
        token = self.session_token()
        if token:
            with self.application.db.connect() as connection:
                connection.execute("DELETE FROM sessions WHERE token_hash = ?", (token_digest(token),))
        self.send_json(200, {"ok": True}, self.clear_cookie())

    def placement(self):
        user = self.require_user()
        data = self.read_json()
        answers = data.get("answers", {})
        if not isinstance(answers, dict):
            raise ApiError(400, "Les réponses doivent être un objet")
        result = evaluate_placement(answers)
        profile = save_profile_levels(self.application.db, user["id"], result["levels"])
        for skill in SKILLS:
            details = result["details"][skill]
            score = round(sum(item["score"] for item in details) / len(details), 3) if details else 0.0
            record_attempt(
                self.application.db,
                user["id"],
                None,
                skill,
                "placement",
                json.dumps(answers, ensure_ascii=False),
                "",
                json.dumps(details, ensure_ascii=False),
                score
            )
        self.send_json(200, {"result": result, "profile": profile})

    def submit_lesson(self, lesson_id, skill):
        user = self.require_user()
        lesson = get_lesson(lesson_id)
        if lesson is None:
            raise ApiError(404, "Leçon introuvable")
        data = self.read_json()
        duration = data.get("duration_seconds", 0)
        if skill == "reading":
            answers = data.get("answers", {})
            if not isinstance(answers, dict):
                raise ApiError(400, "Les réponses doivent être un objet")
            result = score_reading(lesson, answers)
            add_lesson_vocabulary(self.application.db, user["id"], lesson)
            content = json.dumps(lesson["reading"]["questions"], ensure_ascii=False)
            response = json.dumps(answers, ensure_ascii=False)
        elif skill == "writing":
            text = str(data.get("text", ""))
            result = ai.correct_text(text, "writing", lesson["level"], lesson["writing"]["prompt"], lesson["writing"]["min_words"])
            if result["score"] < 0.8:
                add_review_item(self.application.db, user["id"], "grammar", lesson_id, lesson["writing"]["prompt"], result["corrected_text"])
            content = lesson["writing"]["prompt"]
            response = text
        else:
            transcript = str(data.get("transcript", "")).strip()
            if not transcript:
                raise ApiError(400, "La transcription orale est vide")
            result = ai.correct_text(transcript, "speaking", lesson["level"], lesson["speaking"]["prompt"], lesson["speaking"]["min_words"])
            if result["score"] < 0.8:
                add_review_item(self.application.db, user["id"], "phrase", lesson_id, lesson["speaking"]["prompt"], result["corrected_text"])
            content = lesson["speaking"]["prompt"]
            response = transcript
        profile = record_attempt(
            self.application.db,
            user["id"],
            lesson_id,
            skill,
            "lesson",
            content,
            response,
            json.dumps(result, ensure_ascii=False),
            result["score"],
            duration
        )
        self.send_json(200, {"result": result, "profile": profile})

    def submit_review(self, item_id):
        user = self.require_user()
        data = self.read_json()
        correct = data.get("correct")
        if not isinstance(correct, bool):
            raise ApiError(400, "La réponse de révision doit être booléenne")
        item = review_answer(self.application.db, user["id"], item_id, correct)
        if item is None:
            raise ApiError(404, "Révision introuvable")
        self.send_json(200, {"item": item, "due_reviews": get_bootstrap(self.application.db, user["id"])["stats"]["due_reviews"]})

    def save_settings(self):
        user = self.require_user()
        data = self.read_json()
        theme = data.get("theme", "light")
        daily_goal = data.get("daily_goal", 20)
        if theme not in ("light", "dark"):
            raise ApiError(400, "Thème invalide")
        if not isinstance(daily_goal, int) or not 5 <= daily_goal <= 200:
            raise ApiError(400, "Objectif journalier invalide")
        settings = update_settings(self.application.db, user["id"], theme, daily_goal)
        self.send_json(200, {"settings": settings})

    def coach(self):
        user = self.require_user()
        data = self.read_json()
        message = str(data.get("message", "")).strip()
        if not message:
            raise ApiError(400, "Message vide")
        lesson = get_lesson(data.get("lesson_id")) if data.get("lesson_id") else None
        context = f"Leçon : {lesson['title']} ({lesson['level']})" if lesson else "Conversation libre"
        reply = ai.coach_reply(message, context)
        record_attempt(self.application.db, user["id"], lesson["id"] if lesson else None, "speaking", "coach", message, reply, "", None)
        self.send_json(200, {"reply": reply})


def create_server(host, port, db_path, static_dir):
    server = ThreadingHTTPServer((host, port), AcademyHandler)
    server.application = AcademyApplication(db_path, static_dir)
    server.daemon_threads = True
    return server
