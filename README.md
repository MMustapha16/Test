# Simulation de robot humanoïde

Simulation Python avec PyBullet d’un robot humanoïde. Le robot a une base libre et reste debout grâce à un contrôleur PD stable des articulations.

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
python simulation.py --headless --steps 6000
```

## Tests

```bash
python -m unittest discover -s tests -t .
```
