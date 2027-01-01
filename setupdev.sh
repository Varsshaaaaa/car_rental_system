#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT_DIR"

echo "Setting up backend..."
python3.13 -m venv env
# shellcheck disable=SC1091
source env/bin/activate
pip install -r requirements.txt
pip install --ignore-requires-python ./car_rental_sdk
alembic upgrade head

python scripts/seed_if_empty.py

echo "Setting up frontend..."
cd frontend
npm install
cd ..

echo "Setup complete."
