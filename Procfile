release: python manage.py migrate --noinput
web: gunicorn bookstore.wsgi:application --bind 0.0.0.0:$PORT --access-logfile -
