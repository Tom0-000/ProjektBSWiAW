#!/bin/bash
# [R-09] JEDNORAZOWO na serwerze (jako root, w /opt/app):
#   1. wgrywa obecne .env i .env.migrator do AWS Secrets Manager (sekret secure-forum/app-env),
#   2. bezpiecznie usuwa te pliki z dysku (shred),
#   3. odtwarza je w pamięci RAM przez render_env.sh i restartuje aplikację.
# Hasła nie zmieniają się, zmienia się tylko miejsce ich przechowywania.
set -euo pipefail
cd "$(dirname "$0")/.."
REGION="${REGION:-eu-central-1}"
SECRET_ID="${SECRET_ID:-secure-forum/app-env}"

if [[ -L .env ]]; then
  echo "Hasła są już w Secrets Manager (.env jest dowiązaniem). Nic do zrobienia."
  exit 0
fi
[[ -f .env && -f .env.migrator ]] || { echo "BŁĄD: brak .env lub .env.migrator w $(pwd)" >&2; exit 1; }

echo ">> Wgrywam konfigurację do Secrets Manager ($SECRET_ID)"
python3 -c '
import json, sys
data = {}
for path in sys.argv[1:]:
    for line in open(path):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            data[key] = value
print(json.dumps(data))
' .env .env.migrator \
  | aws secretsmanager put-secret-value --region "$REGION" --secret-id "$SECRET_ID" \
      --secret-string file:///dev/stdin --query VersionId --output text

echo ">> Usuwam pliki z hasłami z dysku"
shred -u .env .env.migrator

echo ">> Pobieram konfigurację z powrotem (tylko do RAM)"
bash deploy/render_env.sh

echo ">> Restart aplikacji z nową konfiguracją"
docker compose -f docker-compose.prod.yml up -d --force-recreate
echo ">> Gotowe. ls -l .env pokazuje dowiązanie do /run/secure-forum."
