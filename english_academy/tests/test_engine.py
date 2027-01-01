import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from academy.auth import hash_password, verify_password
from academy.curriculum import PLACEMENT_QUESTIONS, get_lesson
from academy.db import Database, utc_now
from academy.engine import (
    add_review_item,
    evaluate_placement,
    get_profile,
    record_attempt,
    review_answer,
)


class EngineTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.db = Database(Path(self.directory.name) / "test.db")
        with self.db.connect() as connection:
            cursor = connection.execute("INSERT INTO users (email, password_hash, created_at) VALUES (?, ?, ?)", ("learner@example.com", hash_password("password123"), utc_now()))
            self.user_id = cursor.lastrowid
            connection.execute("INSERT INTO profiles (user_id, reading_level, writing_level, speaking_level, general_level, updated_at) VALUES (?, 'A1', 'A1', 'A1', 'A1', ?)", (self.user_id, utc_now()))

    def tearDown(self):
        self.directory.cleanup()

    def test_password_hash_is_verifiable(self):
        stored = hash_password("secret-password")
        self.assertTrue(verify_password("secret-password", stored))
        self.assertFalse(verify_password("wrong-password", stored))

    def test_empty_placement_stays_at_a1(self):
        result = evaluate_placement({})
        self.assertEqual(result["levels"], {"reading": "A1", "writing": "A1", "speaking": "A1"})
        self.assertEqual(result["general_level"], "A1")

    def test_perfect_placement_reaches_c1(self):
        answers = {}
        for question in PLACEMENT_QUESTIONS:
            answers[question["id"]] = "word " * question.get("min_words", 1) if question.get("kind") == "text" else question["answer"]
        result = evaluate_placement(answers)
        self.assertEqual(result["levels"], {"reading": "C1", "writing": "C1", "speaking": "C1"})
        self.assertEqual(result["general_level"], "C1")

    def test_high_score_moves_only_the_matching_skill(self):
        profile = record_attempt(self.db, self.user_id, "a1-present-yourself", "reading", "lesson", "", "", "", 0.95)
        self.assertEqual(profile["reading_level"], "A2")
        self.assertEqual(profile["writing_level"], "A1")
        self.assertEqual(profile["general_level"], "A1")

    def test_low_score_does_not_move_level(self):
        profile = record_attempt(self.db, self.user_id, "a1-present-yourself", "writing", "lesson", "", "", "", 0.2)
        self.assertEqual(profile["writing_level"], "A1")

    def test_review_answer_schedules_next_interval(self):
        add_review_item(self.db, self.user_id, "word", "example", "example", "exemple")
        with self.db.connect() as connection:
            item = connection.execute("SELECT * FROM review_items WHERE user_id = ?", (self.user_id,)).fetchone()
        updated = review_answer(self.db, self.user_id, item["id"], True)
        self.assertEqual(updated["interval_days"], 1)
        self.assertEqual(updated["reps"], 1)
        self.assertGreater(datetime.fromisoformat(updated["due_at"]), datetime.now().astimezone())
        updated = review_answer(self.db, self.user_id, item["id"], False)
        self.assertEqual(updated["lapses"], 1)
        self.assertEqual(updated["interval_days"], 0)

    def test_lesson_has_linked_skills(self):
        lesson = get_lesson("a1-present-yourself")
        self.assertEqual(lesson["level"], "A1")
        self.assertIn("prompt", lesson["writing"])
        self.assertIn("prompt", lesson["speaking"])
        self.assertEqual(get_profile(self.db, self.user_id)["general_level"], "A1")


if __name__ == "__main__":
    unittest.main()
