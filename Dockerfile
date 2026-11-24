FROM python:3.13.18-slim-bookworm@sha256:a5a7017efc5969e00ae2b91c8eb0631049a569652aa4ffc4501769049ae45c72
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends openssl && rm -rf /var/lib/apt/lists/*
COPY requirements.txt requirements-server.txt ./
RUN python -m pip install --upgrade pip==26.3 \
    && python -m pip install -r requirements-server.txt
ENV DJANGO_STATIC_ROOT=/opt/sarhad-static
COPY . .
RUN DJANGO_SECRET_KEY=build-only-static-files-placeholder-8562814 DJANGO_DEBUG=0 python manage.py collectstatic --noinput
RUN useradd --create-home --uid 10001 sarhad && chown -R sarhad:sarhad /app
USER sarhad
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--forwarded-allow-ips=", "--workers", "2", "--threads", "10", "--access-logfile", "-", "--access-logformat", "%(m)s %(U)s %(s)s %(D)s"]
