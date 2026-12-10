#!/bin/sh
set -eu
: "${PORT:?Render must provide PORT}"
python manage.py migrate --noinput
python manage.py collectstatic --noinput
exec gunicorn bookstore.wsgi:application --bind "0.0.0.0:$PORT" --access-logfile -
