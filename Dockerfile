# syntax=docker/dockerfile:1
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

# [R-07] poprawki bezpieczeństwa Debiana, które wyszły po zbudowaniu obrazu bazowego
# (Trivy: glibc, openssl, zstd). Obraz bazowy aktualizuje się wolniej niż repozytorium security.
RUN apt-get update \
    && apt-get upgrade -y --no-install-recommends \
    && rm -rf /var/lib/apt/lists/*

# [R-07] aplikacja działa jako zwykły użytkownik, nie root
RUN useradd --create-home --uid 10001 app
WORKDIR /app

# [W-23] certyfikaty CA Amazon RDS do weryfikacji TLS połączenia z bazą (sslmode=verify-full)
ADD --chmod=644 https://truststore.pki.rds.amazonaws.com/global/global-bundle.pem /etc/ssl/certs/rds-global-bundle.pem

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY --chown=app:app . .
# Klucz tylko na czas budowania — nie jest sekretem i nie trafia do runtime
RUN DJANGO_SECRET_KEY=build-only-not-a-secret python manage.py collectstatic --noinput

USER app
EXPOSE 8000
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "3", "--access-logfile", "-"]
