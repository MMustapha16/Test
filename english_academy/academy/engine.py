import json
import re
from datetime import datetime, timedelta, timezone

from .curriculum import LESSONS, LEVELS, PLACEMENT_QUESTIONS, SKILLS, get_lesson
from .db import utc_now


def level_index(level):
    return LEVELS.index(level) if level in LEVELS else 0


def general_level(levels):
    return min((levels.get(skill, "A1") for skill in SKILLS), key=level_index)


def estimate_text_score(text, min_words):
    words = re.findall(r"\b[\w']+\b", text or "", flags=re.UNICODE)
    if not words or min_words <= 0:
        return 0.0
    score = min(1.0, len(words) / min_words)
    if len(words) < min_words * 0.5:
        score *= 0.5
    return round(score, 3)


def score_answer(question, answer):
    if question.get("kind") == "text":
        return estimate_text_score(str(answer or ""), question.get("min_words", 20))
    if answer is None:
        return 0.0
    expected = str(question.get("answer", "")).strip().casefold()
    actual = str(answer).strip().casefold()
    return 1.0 if actual == expected else 0.0


def evaluate_placement(answers):
    levels = {}
    details = {}
    answers = answers or {}
    for skill in SKILLS:
        current_level = "A1"
        skill_details = []
        for level in LEVELS:
            question = next((item for item in PLACEMENT_QUESTIONS if item["skill"] == skill and item["level"] == level), None)
            if question is None:
                continue
            answer = answers.get(question["id"], "")
            score = score_answer(question, answer)
            skill_details.append({
                "question_id": question["id"],
                "level": level,
                "score": score,
                "answer": answer,
                "expected": question.get("answer", "")
            })
            if score >= 0.6:
                current_level = level
            else:
                break
        levels[skill] = current_level
        details[skill] = skill_details
    return {"levels": levels, "general_level": general_level(levels), "details": details}


def score_reading(lesson, answers):
    answers = answers or {}
    details = []
    total = 0.0
    for question in lesson["reading"]["questions"]:
        answer = answers.get(question["id"], "")
        score = score_answer(question, answer)
        total += score
        details.append({
            "question_id": question["id"],
            "correct": score >= 0.6,
            "expected": question["answer"],
            "answer": answer
        })
    score = round(total / len(details), 3) if details else 0.0
    feedback = ["Bonne compréhension du texte."] if score >= 0.8 else ["Relis le texte et compare les réponses avec les questions."]
    return {"score": score, "feedback": feedback, "details": details}


def heuristic_correction(text, skill, min_words):
    original = (text or "").strip()
    if not original:
        return {"score": 0.0, "feedback": ["Écris d’abord une réponse en anglais."], "corrected_text": "", "word_count": 0}
    corrected = original
    feedback = []
    replacements = [
        (r"\bim\b", "I'm", "Pense à l’apostrophe dans “I'm”."),
        (r"\bdont\b", "don't", "Pense à l’apostrophe dans “don't”."),
        (r"\balot\b", "a lot", "Écris “a lot” en deux mots."),
        (r"\bmore informations\b", "more information", "“Information” est indénombrable : pas de “s”."),
        (r"\bshe go\b", "she goes", "Avec “she”, la troisième personne demande “goes”."),
        (r"\bthey is\b", "they are", "Avec “they”, utilise “are”."),
        (r"\bhe don't\b", "he doesn't", "Avec “he”, utilise “doesn't”.")
    ]
    for pattern, replacement, message in replacements:
        updated = re.sub(pattern, replacement, corrected, flags=re.IGNORECASE)
        if updated != corrected:
            corrected = updated
            feedback.append(message)
    if corrected and corrected[0].islower():
        corrected = corrected[0].upper() + corrected[1:]
        feedback.append("Commence la phrase par une majuscule.")
    if corrected and corrected[-1] not in ".!?":
        corrected += "."
        feedback.append("Termine la phrase par un point ou un point d’interrogation.")
    word_count = len(re.findall(r"\b[\w']+\b", corrected, flags=re.UNICODE))
    if word_count < min_words:
        feedback.append(f"Ta production compte {word_count} mots ; vise au moins {min_words} mots en ajoutant des détails.")
    if not feedback:
        feedback.append("Bonne production ! Relis-la pour vérifier la fluidité et le vocabulaire.")
    score = estimate_text_score(corrected, min_words)
    penalty = min(0.3, 0.06 * sum(1 for message in feedback if not message.startswith("Bonne")))
    score = round(max(0.0, score - penalty), 3)
    return {"score": score, "feedback": feedback, "corrected_text": corrected, "word_count": word_count}


def get_profile(db, user_id):
    with db.connect() as connection:
        row = connection.execute("SELECT * FROM profiles WHERE user_id = ?", (user_id,)).fetchone()
        if row is None:
            now = utc_now()
            connection.execute(
                "INSERT INTO profiles (user_id, reading_level, writing_level, speaking_level, general_level, updated_at) VALUES (?, 'A1', 'A1', 'A1', 'A1', ?)",
                (user_id, now)
            )
            row = connection.execute("SELECT * FROM profiles WHERE user_id = ?", (user_id,)).fetchone()
        return dict(row)


def save_profile_levels(db, user_id, levels):
    general = general_level(levels)
    with db.connect() as connection:
        connection.execute(
            "UPDATE profiles SET reading_level = ?, writing_level = ?, speaking_level = ?, general_level = ?, updated_at = ? WHERE user_id = ?",
            (levels.get("reading", "A1"), levels.get("writing", "A1"), levels.get("speaking", "A1"), general, utc_now(), user_id)
        )
    return get_profile(db, user_id)


def record_attempt(db, user_id, lesson_id, skill, kind, content, response, feedback, score, duration_seconds=0):
    with db.connect() as connection:
        connection.execute(
            "INSERT INTO attempts (user_id, lesson_id, skill, kind, content, response, feedback, score, duration_seconds, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (user_id, lesson_id, skill, kind, content or "", response or "", feedback or "", score, int(duration_seconds or 0), utc_now())
        )
        if lesson_id and kind == "lesson":
            lesson = get_lesson(lesson_id)
            profile = connection.execute("SELECT * FROM profiles WHERE user_id = ?", (user_id,)).fetchone()
            if lesson and profile and score is not None:
                current_level = profile[f"{skill}_level"]
                if score >= 0.8 and level_index(lesson["level"]) == level_index(current_level) and level_index(current_level) < len(LEVELS) - 1:
                    next_level = LEVELS[level_index(current_level) + 1]
                    connection.execute(f"UPDATE profiles SET {skill}_level = ? WHERE user_id = ?", (next_level, user_id))
            latest = {}
            for row in connection.execute(
                "SELECT skill, score FROM attempts WHERE user_id = ? AND lesson_id = ? AND kind = 'lesson' ORDER BY id",
                (user_id, lesson_id)
            ):
                latest[row["skill"]] = row["score"]
            if all(skill_name in latest for skill_name in SKILLS):
                average = round(sum(latest[skill_name] or 0 for skill_name in SKILLS) / len(SKILLS), 3)
                connection.execute(
                    "INSERT INTO lesson_progress (user_id, lesson_id, completed, score, updated_at) VALUES (?, ?, 1, ?, ?) ON CONFLICT(user_id, lesson_id) DO UPDATE SET completed = 1, score = excluded.score, updated_at = excluded.updated_at",
                    (user_id, lesson_id, average, utc_now())
                )
            profile = connection.execute("SELECT * FROM profiles WHERE user_id = ?", (user_id,)).fetchone()
            if profile:
                levels = {skill_name: profile[f"{skill_name}_level"] for skill_name in SKILLS}
                connection.execute(
                    "UPDATE profiles SET general_level = ?, updated_at = ? WHERE user_id = ?",
                    (general_level(levels), utc_now(), user_id)
                )
    return get_profile(db, user_id)


def add_review_item(db, user_id, item_type, item_key, prompt, answer="", due_at=None):
    with db.connect() as connection:
        connection.execute(
            "INSERT INTO review_items (user_id, item_type, item_key, prompt, answer, due_at) VALUES (?, ?, ?, ?, ?, ?) ON CONFLICT(user_id, item_type, item_key) DO NOTHING",
            (user_id, item_type, item_key, prompt, answer or "", due_at or utc_now())
        )


def add_lesson_vocabulary(db, user_id, lesson):
    for item in lesson["reading"]["vocabulary"]:
        with db.connect() as connection:
            connection.execute(
                "INSERT INTO vocabulary (user_id, term, translation, level) VALUES (?, ?, ?, ?) ON CONFLICT(user_id, term) DO NOTHING",
                (user_id, item["term"], item["translation"], lesson["level"])
            )
        add_review_item(db, user_id, "word", item["term"], item["term"], item["translation"])


def due_reviews(db, user_id, limit=50):
    with db.connect() as connection:
        rows = connection.execute(
            "SELECT * FROM review_items WHERE user_id = ? AND due_at <= ? ORDER BY due_at LIMIT ?",
            (user_id, utc_now(), limit)
        ).fetchall()
        return [dict(row) for row in rows]


def review_answer(db, user_id, item_id, correct):
    with db.connect() as connection:
        row = connection.execute("SELECT * FROM review_items WHERE id = ? AND user_id = ?", (item_id, user_id)).fetchone()
        if row is None:
            return None
        now = datetime.now(timezone.utc)
        if correct:
            reps = row["reps"] + 1
            ease = min(3.0, row["ease"] + 0.15)
            interval = 1 if reps == 1 or not row["interval_days"] else max(1, round(row["interval_days"] * ease))
            due_at = (now + timedelta(days=interval)).isoformat()
            lapses = row["lapses"]
        else:
            reps = 0
            ease = max(1.3, row["ease"] - 0.2)
            interval = 0
            lapses = row["lapses"] + 1
            due_at = (now + timedelta(minutes=10)).isoformat()
        connection.execute(
            "UPDATE review_items SET due_at = ?, interval_days = ?, ease = ?, reps = ?, lapses = ? WHERE id = ?",
            (due_at, interval, ease, reps, lapses, item_id)
        )
        if row["item_type"] == "word":
            connection.execute(
                "UPDATE vocabulary SET review_count = review_count + 1, correct_count = correct_count + ?, status = ?, last_reviewed_at = ? WHERE user_id = ? AND term = ?",
                (1 if correct else 0, "known" if correct and reps >= 2 else "learning", now.isoformat(), user_id, row["item_key"])
            )
        updated = connection.execute("SELECT * FROM review_items WHERE id = ?", (item_id,)).fetchone()
        return dict(updated)


def lesson_summary(lesson, progress):
    return {
        "id": lesson["id"],
        "level": lesson["level"],
        "theme": lesson["theme"],
        "title": lesson["title"],
        "completed": bool(progress.get(lesson["id"], {}).get("completed")),
        "score": progress.get(lesson["id"], {}).get("score", 0)
    }


def current_lesson(profile, progress):
    incomplete = [lesson for lesson in LESSONS if not progress.get(lesson["id"], {}).get("completed")]
    if not incomplete:
        return LESSONS[-1]
    allowed = [lesson for lesson in incomplete if level_index(lesson["level"]) <= level_index(profile["general_level"]) + 1]
    return allowed[0] if allowed else incomplete[0]


def get_stats(db, user_id):
    with db.connect() as connection:
        completed = connection.execute("SELECT COUNT(*) FROM lesson_progress WHERE user_id = ? AND completed = 1", (user_id,)).fetchone()[0]
        words = connection.execute("SELECT COUNT(*) FROM vocabulary WHERE user_id = ?", (user_id,)).fetchone()[0]
        attempts = connection.execute("SELECT score, duration_seconds FROM attempts WHERE user_id = ? AND score IS NOT NULL", (user_id,)).fetchall()
        due = connection.execute("SELECT COUNT(*) FROM review_items WHERE user_id = ? AND due_at <= ?", (user_id, utc_now())).fetchone()[0]
    scores = [row["score"] for row in attempts]
    return {
        "lessons_completed": completed,
        "words_learned": words,
        "learning_seconds": sum(row["duration_seconds"] for row in attempts),
        "success_rate": round(sum(scores) / len(scores) * 100) if scores else 0,
        "due_reviews": due
    }


def get_bootstrap(db, user_id):
    profile = get_profile(db, user_id)
    with db.connect() as connection:
        rows = connection.execute("SELECT * FROM lesson_progress WHERE user_id = ?", (user_id,)).fetchall()
    progress = {row["lesson_id"]: dict(row) for row in rows}
    lesson = current_lesson(profile, progress)
    return {
        "profile": profile,
        "current_lesson": lesson,
        "lessons": [lesson_summary(item, progress) for item in LESSONS],
        "stats": get_stats(db, user_id),
        "settings": get_settings(db, user_id)
    }


def get_progress(db, user_id):
    with db.connect() as connection:
        rows = connection.execute(
            "SELECT skill, score, created_at FROM attempts WHERE user_id = ? AND kind = 'lesson' AND score IS NOT NULL ORDER BY created_at",
            (user_id,)
        ).fetchall()
    grouped = {}
    for row in rows:
        day = row["created_at"][:10]
        grouped.setdefault(day, {skill: [] for skill in SKILLS})
        grouped[day][row["skill"]].append(row["score"])
    history = []
    for day in sorted(grouped):
        entry = {"date": day}
        for skill in SKILLS:
            values = grouped[day][skill]
            entry[skill] = round(sum(values) / len(values), 3) if values else None
        history.append(entry)
    profile = get_profile(db, user_id)
    levels = {skill: profile[f"{skill}_level"] for skill in SKILLS}
    strongest = max(SKILLS, key=lambda skill: level_index(levels[skill]))
    weakest = min(SKILLS, key=lambda skill: level_index(levels[skill]))
    return {
        "stats": get_stats(db, user_id),
        "profile": profile,
        "history": history,
        "strengths": [f"{strongest.capitalize()} est ta compétence la plus solide."],
        "weaknesses": [f"{weakest.capitalize()} demande encore de la pratique."]
    }


def get_vocabulary(db, user_id):
    with db.connect() as connection:
        rows = connection.execute("SELECT * FROM vocabulary WHERE user_id = ? ORDER BY id DESC", (user_id,)).fetchall()
        return [dict(row) for row in rows]


def get_settings(db, user_id):
    with db.connect() as connection:
        row = connection.execute("SELECT * FROM user_settings WHERE user_id = ?", (user_id,)).fetchone()
        if row is None:
            connection.execute("INSERT INTO user_settings (user_id, theme, daily_goal, updated_at) VALUES (?, 'light', 20, ?)", (user_id, utc_now()))
            row = connection.execute("SELECT * FROM user_settings WHERE user_id = ?", (user_id,)).fetchone()
        return {"theme": row["theme"], "daily_goal": row["daily_goal"]}


def update_settings(db, user_id, theme, daily_goal):
    with db.connect() as connection:
        connection.execute(
            "INSERT INTO user_settings (user_id, theme, daily_goal, updated_at) VALUES (?, ?, ?, ?) ON CONFLICT(user_id) DO UPDATE SET theme = excluded.theme, daily_goal = excluded.daily_goal, updated_at = excluded.updated_at",
            (user_id, theme, daily_goal, utc_now())
        )
    return get_settings(db, user_id)


def attempts_for_lesson(db, user_id, lesson_id):
    with db.connect() as connection:
        rows = connection.execute("SELECT * FROM attempts WHERE user_id = ? AND lesson_id = ? ORDER BY id", (user_id, lesson_id)).fetchall()
        return [dict(row) for row in rows]


def attempts_json(rows):
    return json.dumps(rows, ensure_ascii=False)
