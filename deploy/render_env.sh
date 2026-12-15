#!/bin/bash
# [R-09] Pobiera konfigurację aplikacji z AWS Secrets Manager przez rolę IAM serwera
# (bez kluczy) i zapisuje ją WYŁĄCZNIE w pamięci RAM: /run/secure-forum (tmpfs).
# .env i .env.migrator w /opt/app to tylko dowiązania do tych plików.
# Uruchamiane przy każdym wdrożeniu (deploy.sh, .github/workflows/deploy.yml).
set -euo pipefail
cd "$(dirname "$0")/.."
REGION="${REGION:-eu-central-1}"
SECRET_ID="${SECRET_ID:-secure-forum/app-env}"
RUN_DIR=/run/secure-forum

if ! SECRET_JSON=$(aws secretsmanager get-secret-value --region "$REGION" --secret-id "$SECRET_ID" \
      --query SecretString --output text 2>/dev/null); then
  if [[ -f .env && ! -L .env ]]; then
    echo "UWAGA: brak konfiguracji w Secrets Manager ($SECRET_ID) - używam lokalnego .env."
    echo "       Przenieś hasła: bash deploy/migrate_env_to_secrets.sh"
    exit 0
  fi
  echo "BŁĄD: nie mogę pobrać $SECRET_ID z Secrets Manager, a lokalnego .env nie ma." >&2
  exit 1
fi

umask 077
mkdir -p "$RUN_DIR"
printf '%s' "$SECRET_JSON" | python3 -c '
import json, sys
data = json.load(sys.stdin)
with open(sys.argv[1], "w") as app, open(sys.argv[2], "w") as mig:
    for key, value in data.items():
        (mig if key.startswith("MIGRATOR_") else app).write(f"{key}={value}\n")
' "$RUN_DIR/.env" "$RUN_DIR/.env.migrator"

ln -sfn "$RUN_DIR/.env" .env
ln -sfn "$RUN_DIR/.env.migrator" .env.migrator
echo "Konfiguracja pobrana z Secrets Manager ($SECRET_ID) do pamięci RAM ($RUN_DIR)."
