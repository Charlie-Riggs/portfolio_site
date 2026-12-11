#!/usr/bin/env bash
set -euo pipefail

python -m pip install -r requirements.txt
python manage.py check --deploy --fail-level ERROR
python manage.py makemigrations --check --dry-run
python manage.py collectstatic --noinput --clear
python manage.py migrate --noinput
python manage.py seed_portfolio
