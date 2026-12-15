# Wdrożenie na AWS

Cała instrukcja krok po kroku: [`infra/README.md`](../infra/README.md). Architektura: [`architecture.md`](architecture.md).

- **Infrastruktura w kodzie (R-02):** Terraform w `infra/`. `terraform apply` tworzy sieć, security groups, RDS, EC2, ALB z certyfikatem, rekordy DNS, WAF, logi z alarmem, sekret konfiguracji i rolę OIDC dla GitHub Actions.
- **Pierwsze przygotowanie serwera** (raz, przez SSM Session Manager):
  1. `deploy/init_server.sh`: zakłada w RDS konta `migrator` (właściciel schematu, tylko `migrate`) i `app` (tylko SELECT/INSERT/UPDATE/DELETE) (W-20) oraz generuje losowe hasła i `SECRET_KEY`,
  2. `deploy/deploy.sh`: pierwsze wdrożenie,
  3. `deploy/migrate_env_to_secrets.sh`: przenosi konfigurację z hasłami do AWS Secrets Manager i usuwa ją z dysku (R-09).
- **Hasła (R-09):** hasło główne RDS i konfiguracja aplikacji (`secure-forum/app-env`) są w AWS Secrets Manager. Przy każdym wdrożeniu `deploy/render_env.sh` pobiera je rolą IAM serwera i zapisuje tylko w pamięci RAM (`/run/secure-forum`). W repo, w stanie Terraform i na dysku serwera nie ma haseł.
- **Aktualizacje:** automatycznie po merge do `main` przez [`deploy.yml`](../.github/workflows/deploy.yml) (W-24, OIDC + SSM). Migracje idą kontem `migrator`, aplikacja działa kontem `app`. Ręcznie: `deploy/deploy.sh`.
- **Logi (R-05):** CloudWatch → Log groups → `/secure-forum/app`; alarm `secure-forum-many-failed-logins` wysyła mail przy ≥5 nieudanych logowaniach w 5 min.
- **Po obronie:** `terraform destroy` w `infra/`, usunięcie użytkownika IAM `terraform`, wyłączenie automatycznego odnowienia domeny.
