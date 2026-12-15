# Wdrożenie na AWS

Cała instrukcja krok po kroku: [`infra/README.md`](../infra/README.md).

- **Architektura:** ALB (HTTPS, certyfikat ACM, HTTP→HTTPS) → EC2 z Dockerem (bez SSH, dostęp przez SSM) → RDS PostgreSQL w podsieciach prywatnych z wymuszonym TLS.
- **Infrastruktura w kodzie:** Terraform w `infra/` (R-02).
- **Konta bazy (W-20):** tworzy je `deploy/init_server.sh`:
  - `migrator`: właściciel schematu, używany tylko do `migrate`,
  - `app`: tylko SELECT/INSERT/UPDATE/DELETE, na nim działa aplikacja.
- **Hasła:** konto główne RDS w AWS Secrets Manager, hasła `migrator`/`app` i `SECRET_KEY` wygenerowane losowo do `/opt/app/.env` i `.env.migrator` (chmod 600) na serwerze. Nigdy w repo.
- **Aktualizacje:** automatycznie z `.github/workflows/deploy.yml` (W-24), ręcznie: `deploy/deploy.sh`.
