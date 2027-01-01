# Simulation de robot humanoïde

Simulation Python avec PyBullet d’un robot humanoïde. Le modèle fourni avec PyBullet est redimensionné à environ 1,94 m, placé sur un plan et animé par des moteurs d’articulation. La base est fixe pour garder la démo stable.

## Installation

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Lancer la simulation

```bash
python simulation.py
```

Pour une exécution sans interface graphique :

```bash
python simulation.py --headless --steps 600
```

## Tests

```bash
python -m unittest discover -s tests -t .
```
