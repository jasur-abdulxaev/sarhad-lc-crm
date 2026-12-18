ARG PYTHON_IMAGE=python:3.13.18-slim-bookworm@sha256:a5a7017efc5969e00ae2b91c8eb0631049a569652aa4ffc4501769049ae45c72

FROM ${PYTHON_IMAGE} AS dependencies
ENV PIP_NO_CACHE_DIR=1
WORKDIR /build
COPY requirements.txt requirements-server.txt ./
RUN python -m pip install --upgrade pip==26.3 \
    && python -m venv --without-pip /opt/sarhad-venv \
    && python -m pip --python /opt/sarhad-venv/bin/python install -r requirements-server.txt

FROM ${PYTHON_IMAGE}
ENV PATH=/opt/sarhad-venv/bin:$PATH PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
# Bookworm security updates for packages inherited by the pinned base.
RUN apt-get update \
    && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
        openssl libpam-modules libpam-modules-bin libpam-runtime libpam0g libzstd1 zlib1g \
        libc6 libc-bin bsdutils libblkid1 libmount1 libsmartcols1 libuuid1 mount util-linux util-linux-extra \
        login passwd \
    && rm -rf /var/lib/apt/lists/*
RUN /usr/local/bin/python -m pip uninstall -y pip \
    && /usr/local/bin/python -c "import shutil; from pathlib import Path; import sysconfig; shutil.rmtree(Path(sysconfig.get_path('stdlib')) / 'ensurepip')"
COPY --from=dependencies /opt/sarhad-venv /opt/sarhad-venv
ENV DJANGO_STATIC_ROOT=/opt/sarhad-static
COPY . .
RUN DJANGO_SECRET_KEY=build-only-static-files-placeholder-8562814 DJANGO_DEBUG=0 python manage.py collectstatic --noinput
RUN useradd --create-home --uid 10001 sarhad && chown -R sarhad:sarhad /app
USER sarhad
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--forwarded-allow-ips=", "--workers", "2", "--threads", "10", "--access-logfile", "-", "--access-logformat", "%(m)s %(U)s %(s)s %(D)s"]
