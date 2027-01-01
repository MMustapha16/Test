import json
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.cookiejar import CookieJar
from unittest import mock
from pathlib import Path

from academy.curriculum import PLACEMENT_QUESTIONS, get_lesson
from academy.server import create_server


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.ai_patch = mock.patch("academy.ai.ai_available", return_value=False)
        self.ai_patch.start()
        self.directory = tempfile.TemporaryDirectory()
        static_dir = Path(__file__).resolve().parents[1] / "static"
        self.server = create_server("127.0.0.1", 0, Path(self.directory.name) / "api.db", static_dir)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base_url = f"http://127.0.0.1:{self.server.server_port}"
        self.opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CookieJar()))

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)
        self.directory.cleanup()
        self.ai_patch.stop()

    def request(self, path, method="GET", data=None):
        body = json.dumps(data).encode("utf-8") if data is not None else None
        request = urllib.request.Request(self.base_url + path, data=body, method=method)
        if body is not None:
            request.add_header("Content-Type", "application/json")
        try:
            with self.opener.open(request, timeout=5) as response:
                return response.status, json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as error:
            return error.code, json.loads(error.read().decode("utf-8"))

    def test_complete_learning_flow(self):
        status, data = self.request("/api/auth/register", "POST", {"email": "learner@example.com", "password": "password123"})
        self.assertEqual(status, 201)
        self.assertEqual(data["user"]["email"], "learner@example.com")

        status, bootstrap = self.request("/api/bootstrap")
        self.assertEqual(status, 200)
        self.assertEqual(bootstrap["profile"]["general_level"], "A1")

        status, questions = self.request("/api/placement/questions")
        self.assertEqual(status, 200)
        self.assertNotIn("answer", questions["questions"][0])

        answers = {}
        for question in PLACEMENT_QUESTIONS:
            answers[question["id"]] = "word " * question.get("min_words", 1) if question.get("kind") == "text" else question["answer"]
        status, placement = self.request("/api/placement", "POST", {"answers": answers})
        self.assertEqual(status, 200)
        self.assertEqual(placement["result"]["general_level"], "C1")

        lesson = get_lesson("a1-present-yourself")
        reading_answers = {question["id"]: question["answer"] for question in lesson["reading"]["questions"]}
        status, reading = self.request("/api/lessons/a1-present-yourself/reading", "POST", {"answers": reading_answers})
        self.assertEqual(status, 200)
        self.assertEqual(reading["result"]["score"], 1.0)

        status, writing = self.request("/api/lessons/a1-present-yourself/writing", "POST", {"text": "My name is Alex. I am from France. I work as a teacher in a school."})
        self.assertEqual(status, 200)
        self.assertIn("corrected_text", writing["result"])

        status, speaking = self.request("/api/lessons/a1-present-yourself/speaking", "POST", {"transcript": "Hello! My name is Alex. I am from France. I work as a teacher and I like music."})
        self.assertEqual(status, 200)
        self.assertIn("score", speaking["result"])

        status, bootstrap = self.request("/api/bootstrap")
        self.assertEqual(status, 200)
        first_lesson = next(item for item in bootstrap["lessons"] if item["id"] == "a1-present-yourself")
        self.assertTrue(first_lesson["completed"])
        self.assertGreater(bootstrap["stats"]["words_learned"], 0)

        status, reviews = self.request("/api/reviews")
        self.assertEqual(status, 200)
        self.assertGreater(len(reviews["items"]), 0)
        status, review = self.request(f"/api/reviews/{reviews['items'][0]['id']}", "POST", {"correct": True})
        self.assertEqual(status, 200)
        self.assertEqual(review["item"]["reps"], 1)

        status, progress = self.request("/api/progress")
        self.assertEqual(status, 200)
        self.assertIn("history", progress)

        status, settings = self.request("/api/settings", "PUT", {"theme": "dark", "daily_goal": 30})
        self.assertEqual(status, 200)
        self.assertEqual(settings["settings"]["theme"], "dark")

        status, _ = self.request("/api/auth/logout", "POST")
        self.assertEqual(status, 200)
        status, _ = self.request("/api/me")
        self.assertEqual(status, 401)

        status, _ = self.request("/api/auth/login", "POST", {"email": "learner@example.com", "password": "password123"})
        self.assertEqual(status, 200)

    def test_invalid_credentials_are_rejected(self):
        status, _ = self.request("/api/auth/login", "POST", {"email": "nobody@example.com", "password": "password123"})
        self.assertEqual(status, 401)
        status, _ = self.request("/api/bootstrap")
        self.assertEqual(status, 401)


if __name__ == "__main__":
    unittest.main()
