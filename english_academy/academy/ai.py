import json
import os
import urllib.request

from .engine import heuristic_correction


API_URL = "https://api.mistral.ai/v1/chat/completions"


def ai_available():
    return bool(os.environ.get("MISTRAL_API_KEY", "").strip())


def request_completion(prompt):
    api_key = os.environ.get("MISTRAL_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("Mistral API key is not configured")
    payload = {
        "model": os.environ.get("MISTRAL_MODEL", "mistral-small-latest"),
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.3
    }
    request = urllib.request.Request(
        API_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        method="POST"
    )
    with urllib.request.urlopen(request, timeout=25) as response:
        body = json.loads(response.read().decode("utf-8"))
    return body["choices"][0]["message"]["content"]


def parse_correction(content, fallback):
    try:
        start = content.find("{")
        end = content.rfind("}")
        if start < 0 or end < start:
            return fallback
        data = json.loads(content[start:end + 1])
        score = float(data.get("score", fallback["score"]))
        feedback = data.get("feedback", fallback["feedback"])
        corrected = data.get("corrected_text", fallback["corrected_text"])
        if not isinstance(feedback, list) or not isinstance(corrected, str):
            return fallback
        return {
            "score": round(max(0.0, min(1.0, score)), 3),
            "feedback": [str(item) for item in feedback][:6],
            "corrected_text": corrected,
            "word_count": fallback.get("word_count", 0),
            "provider": "mistral"
        }
    except (ValueError, TypeError, KeyError, json.JSONDecodeError):
        return fallback


def correct_text(text, skill, level, context="", min_words=None):
    if min_words is None:
        min_words = 40 if skill == "writing" else 30
    fallback = heuristic_correction(text, skill, min_words)
    fallback["provider"] = "local"
    if not ai_available():
        return fallback
    prompt = f"""Tu es un professeur particulier d'anglais de niveau {level}. Corrige la production {skill} de l'utilisateur sans simplement donner la bonne réponse. Explique les erreurs en français, encourage et propose une formulation plus naturelle. Vise au moins {min_words} mots. Réponds uniquement avec un JSON valide contenant score (nombre entre 0 et 1), feedback (liste de courtes chaînes en français) et corrected_text (texte anglais corrigé).\nContexte : {context}\nTexte de l'utilisateur : {text}"""
    try:
        content = request_completion(prompt)
        return parse_correction(content, fallback)
    except Exception:
        return fallback


def coach_reply(message, context=""):
    fallback = "That's interesting! Can you tell me more?\n\nBonne initiative ! Essaie d'ajouter un détail ou une explication pour enrichir ta phrase."
    if not ai_available():
        return fallback
    prompt = f"""Tu es un interlocuteur anglophone bienveillant dans une application d'apprentissage de l'anglais. Réponds en anglais simple et adapte-toi au niveau de l'utilisateur. Pose une question pour poursuivre la conversation. Si l'utilisateur fait une erreur évidente, corrige-la doucement en français après ta réponse.\nContexte : {context}\nMessage de l'utilisateur : {message}"""
    try:
        return request_completion(prompt)
    except Exception:
        return fallback
