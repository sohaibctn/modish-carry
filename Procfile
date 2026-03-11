web: gunicorn modishcarry.wsgi:application --workers 4 --bind 0.0.0.0:$PORT --timeout 120
release: python manage.py migrate --noinput && python manage.py collectstatic --noinput
