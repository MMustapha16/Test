# English Academy

Application web d'apprentissage de l'anglais de A1 à C1. Le parcours relie Reading, Writing et Speaking dans une même leçon et adapte les niveaux à partir des résultats de l'utilisateur.

## Fonctionnalités

- Compte utilisateur avec mot de passe PBKDF2 et session HttpOnly.
- Base SQLite pour les profils, les réponses, les corrections, le vocabulaire et l'historique.
- Test de positionnement avec 15 questions et attribution séparée des niveaux Reading, Writing et Speaking.
- 10 leçons A1, A2, B1, B2 et C1 avec un texte, du vocabulaire, des questions, une production écrite et une production orale liées.
- Correction des productions écrites et orales avec score, explications en français et version corrigée.
- Coach de conversation anglophone.
- Répétition espacée pour le vocabulaire, la grammaire et les phrases.
- Tableau de bord, progression par compétence, statistiques et graphique d'évolution.
- Interface responsive avec modes clair et sombre.
- Reconnaissance vocale et synthèse vocale via les API du navigateur.

## Lancement

Aucune dépendance Python externe n'est nécessaire.

```bash
cd english_academy
python app.py
```

Ouvrir [http://127.0.0.1:8000](http://127.0.0.1:8000). Le serveur écoute uniquement sur `127.0.0.1`.

Variables d'environnement :

- `PORT` : port d'écoute, `8000` par défaut.
- `ENGLISH_ACADEMY_DB` : chemin de la base SQLite, `english_academy.db` par défaut.
- `MISTRAL_API_KEY` : active les corrections et le coach via l'API Mistral.
- `MISTRAL_MODEL` : modèle Mistral, `mistral-small-latest` par défaut.

Sans `MISTRAL_API_KEY`, l'application utilise un correcteur local déterministe et un coach de repli. La clé API ne doit jamais être commitée dans le dépôt.

## Tests

```bash
cd english_academy
python -m unittest discover -s tests -t . -v
```

Les tests couvrent le hash des mots de passe, le positionnement, les règles de progression, la répétition espacée et un parcours HTTP complet : inscription, placement, lecture, écriture, oral, révisions, paramètres, déconnexion et reconnexion.

## Structure

- `app.py` : point d'entrée du serveur local.
- `academy/curriculum.py` : niveaux, leçons et questions de placement.
- `academy/engine.py` : évaluation, adaptation, progression et révisions.
- `academy/ai.py` : corrections Mistral et replis locaux.
- `academy/server.py` : API HTTP et fichiers statiques.
- `academy/db.py` : schéma SQLite.
- `static/` : interface HTML, CSS et JavaScript.
- `tests/` : tests unitaires et d'intégration.

## Notes de production

La reconnaissance vocale dépend du navigateur. L'analyse actuelle porte sur la transcription ; une analyse phonétique fine nécessite un service de speech-to-text dédié. Pour une exposition publique, prévoir également HTTPS, une base managée, des sauvegardes et une politique de conservation des données.
