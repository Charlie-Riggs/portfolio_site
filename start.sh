#!/usr/bin/env bash
set -euo pipefail

python manage.py migrate --noinput
python manage.py seed_portfolio
exec python -m gunicorn --config gunicorn.conf.py config.wsgi:application
