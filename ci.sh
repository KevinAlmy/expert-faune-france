#!/usr/bin/env bash
# Contrôle complet et reproductible : format, lint, typage, registre, tests et couverture,
# sécurité (bandit, pip-audit), validation du plugin. Échoue au premier écart.
# Préalable : python3 -m pip install -r requirements-dev.txt
set -euo pipefail
cd "$(dirname "$0")"
COUV="$(mktemp -t couverture-XXXXXX.json)"
trap 'rm -f "$COUV"' EXIT

echo "== format";   ruff format --check outils tests evaluations
echo "== lint";     ruff check outils tests evaluations
echo "== typage";   mypy
echo "== registre"; python3 -I outils/scripts/efr.py registre
echo "== tests";    python3 -m pytest -q --cov --cov-report=term --cov-report="json:$COUV"
echo "== seuils";   python3 tests/mesures/seuils_couverture.py "$COUV"
echo "== sécurité"; bandit -q -r outils/efr
echo "== dépendances"; pip-audit -r requirements.txt --progress-spinner off
if command -v claude >/dev/null 2>&1; then echo "== plugin"; claude plugin validate .; fi
echo "✔ contrôle complet réussi"
