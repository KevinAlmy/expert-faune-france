#!/usr/bin/env bash
# Contrôle du dépôt : format et lint de l'outillage, tests de structure du skill et des
# évaluations, validation du plugin. Ne lance pas les évaluations comportementales
# (payantes) : voir evaluations/README.md.
# Préalable : python3 -m pip install -r requirements-dev.txt
set -euo pipefail
cd "$(dirname "$0")"
echo "== format"; ruff format --check tests evaluations
echo "== lint";   ruff check tests evaluations
echo "== tests";  python3 -m pytest -q
if command -v claude >/dev/null 2>&1; then echo "== plugin"; claude plugin validate . && claude plugin validate plugin; fi
echo "✔ contrôle réussi"
