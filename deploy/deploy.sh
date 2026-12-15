#!/bin/bash
# Ręczne wdrożenie najnowszego main (pierwsze wdrożenie albo awaryjnie).
# Robi to samo co .github/workflows/deploy.yml przez SSM. Uruchom jako root w /opt/app.
set -euo pipefail
cd "$(dirname "$0")/.."

git -c safe.directory="$PWD" fetch --quiet origin main
git -c safe.directory="$PWD" checkout --quiet --detach origin/main

# [R-09] hasła z AWS Secrets Manager do pamięci RAM
bash deploy/render_env.sh

COMPOSE="docker compose -f docker-compose.prod.yml"
$COMPOSE up -d --build --remove-orphans

# Migracje kontem migrator, aplikacja działa kontem app bez prawa do DDL [W-20]
set -a; . ./.env.migrator; set +a
$COMPOSE exec -T -e POSTGRES_USER="$MIGRATOR_USER" -e POSTGRES_PASSWORD="$MIGRATOR_PASSWORD" \
  app python manage.py migrate --noinput
$COMPOSE exec -T app python manage.py audit_default_accounts
docker image prune -f
echo "Wdrożono: $(git -c safe.directory="$PWD" rev-parse --short HEAD)"
