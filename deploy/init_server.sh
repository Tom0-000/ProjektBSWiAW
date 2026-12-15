#!/bin/bash
# JEDNORAZOWO na nowej maszynie EC2 (jako root, w katalogu /opt/app):
#   - tworzy w RDS bazę "app" i dwa konta: migrator (właściciel schematu) i app (tylko DML)  [W-20]
#   - generuje losowe hasła i SECRET_KEY, zapisuje je w .env i .env.migrator (chmod 600)    [W-12]
# Użycie:
#   DOMAIN=twojadomena.click RDS_HOST=<rds_endpoint> SECRET_ARN=<rds_master_secret_arn> bash deploy/init_server.sh
set -euo pipefail
: "${DOMAIN:?Ustaw DOMAIN}" "${RDS_HOST:?Ustaw RDS_HOST}" "${SECRET_ARN:?Ustaw SECRET_ARN}"
REGION="${REGION:-eu-central-1}"
cd "$(dirname "$0")/.."

if [[ -f .env ]]; then
  echo "Plik .env już istnieje — skrypt był już uruchomiony. Przerywam." >&2
  exit 1
fi

MASTER_PW=$(aws secretsmanager get-secret-value --region "$REGION" --secret-id "$SECRET_ARN" \
  --query SecretString --output text | python3 -c 'import json,sys; print(json.load(sys.stdin)["password"])')
MIG_PW=$(openssl rand -hex 24)
APP_PW=$(openssl rand -hex 24)
SECRET_KEY=$(python3 -c 'import secrets; print(secrets.token_urlsafe(50))')

psql_as() {  # psql_as <user> <hasło> <baza>  — SQL ze standardowego wejścia
  docker run --rm -i -e PGPASSWORD="$2" postgres:17-alpine \
    psql "host=$RDS_HOST port=5432 user=$1 dbname=$3 sslmode=require" -v ON_ERROR_STOP=1
}

echo ">> Tworzę konta i bazę"
psql_as dbadmin "$MASTER_PW" postgres <<SQL
CREATE ROLE migrator LOGIN PASSWORD '$MIG_PW';
CREATE ROLE app LOGIN PASSWORD '$APP_PW';
GRANT migrator TO dbadmin;
CREATE DATABASE app OWNER migrator;
SQL

echo ">> Uprawnienia: app dostaje tylko SELECT/INSERT/UPDATE/DELETE"
psql_as migrator "$MIG_PW" app <<SQL
REVOKE ALL ON SCHEMA public FROM PUBLIC;
GRANT USAGE ON SCHEMA public TO app;
ALTER DEFAULT PRIVILEGES FOR ROLE migrator IN SCHEMA public GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO app;
ALTER DEFAULT PRIVILEGES FOR ROLE migrator IN SCHEMA public GRANT USAGE, SELECT ON SEQUENCES TO app;
SQL

umask 077
cat > .env <<ENV
DJANGO_SECRET_KEY=$SECRET_KEY
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=$DOMAIN,www.$DOMAIN
DJANGO_CSRF_TRUSTED_ORIGINS=https://$DOMAIN,https://www.$DOMAIN
DJANGO_HSTS_SECONDS=31536000
DJANGO_SSL_REDIRECT=True
DJANGO_TRUSTED_PROXY_COUNT=1
POSTGRES_HOST=$RDS_HOST
POSTGRES_PORT=5432
POSTGRES_DB=app
POSTGRES_USER=app
POSTGRES_PASSWORD=$APP_PW
POSTGRES_SSLMODE=verify-full
POSTGRES_SSLROOTCERT=/etc/ssl/certs/rds-global-bundle.pem
ENV
cat > .env.migrator <<ENV
MIGRATOR_USER=migrator
MIGRATOR_PASSWORD=$MIG_PW
ENV

echo ">> Gotowe. Teraz: bash deploy/deploy.sh (pierwsze wdrożenie ręcznie)"
