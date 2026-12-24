FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt requirements-deploy.txt ./
RUN python -m pip install --no-cache-dir -r requirements-deploy.txt \
    && groupadd --system --gid 10001 site \
    && useradd --system --uid 10001 --gid site --no-create-home site \
    && install -d -o site -g site -m 0750 /app/staticfiles /var/lib/borsin-site /var/lib/borsin-site/media

COPY . ./
USER site
EXPOSE 8000

CMD ["/bin/sh", "-ec", "python manage.py migrate --noinput && python manage.py collectstatic --noinput && exec gunicorn --bind 0.0.0.0:8000 --workers 1 --access-logfile - config.wsgi:application"]
