# Wdrożenie na AWS (próg 3,0)

Docelowo całość opisujemy w Terraformie w `infra/` (R-02). Poniżej lista zasobów
i kroków niezależna od tego, czy robicie je w Terraformie, czy w konsoli.

## Zasoby

1. **VPC** z 1 podsiecią publiczną i 2 prywatnymi w różnych AZ (RDS wymaga 2 AZ w subnet group).
2. **EC2** (np. `t3.small`, Amazon Linux 2023) w podsieci publicznej:
   - Elastic IP,
   - rola instancji z polityką `AmazonSSMManagedInstanceCore`, żeby logować się przez SSM bez SSH,
   - `sg-app`: wejście 80 i 443 z internetu, bez 22.
3. **RDS PostgreSQL** (`db.t4g.micro`):
   - `publicly_accessible = false`,
   - subnet group z podsieci prywatnych,
   - `sg-db`: 5432 tylko z `sg-app`,
   - szyfrowanie storage włączone.
4. **DNS:** rekord A domeny wskazuje na Elastic IP.
5. **AWS Budgets:** alert e-mailem np. przy $10.

## Pierwsze wdrożenie

```bash
# na EC2 (przez SSM Session Manager)
sudo dnf install -y docker git && sudo systemctl enable --now docker
# docker compose plugin: https://docs.docker.com/compose/install/linux/
# katalog /opt/app = domyślne APP_DIR, którego używa automatyczny deploy (docs/cicd.md)
sudo git clone https://github.com/<org>/<repo>.git /opt/app && cd /opt/app
sudo cp .env.example .env && sudo chmod 600 .env && sudo nano .env   # DOMAIN, ALLOWED_HOSTS, CSRF_TRUSTED_ORIGINS=https://<domena>, POSTGRES_HOST=<endpoint RDS>
sudo docker compose -f docker-compose.prod.yml up -d --build
sudo docker compose -f docker-compose.prod.yml exec app python manage.py migrate
sudo docker compose -f docker-compose.prod.yml exec app python manage.py audit_default_accounts
```

## Użytkownik bazy z minimalnymi uprawnieniami (W-20, na 3,5)

Konto master RDS służy tylko do administracji. Tworzymy dwa konta:
- **migrator:** właściciel schematu, używany wyłącznie do `migrate`,
- **app:** tylko DML.

```sql
CREATE ROLE migrator LOGIN PASSWORD '...';
CREATE ROLE app LOGIN PASSWORD '...';
CREATE DATABASE app OWNER migrator;
\c app
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
GRANT USAGE ON SCHEMA public TO app;
ALTER DEFAULT PRIVILEGES FOR ROLE migrator IN SCHEMA public
  GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO app;
ALTER DEFAULT PRIVILEGES FOR ROLE migrator IN SCHEMA public
  GRANT USAGE, SELECT ON SEQUENCES TO app;
```

Hasła trzymamy w `.env` na serwerze, a od R-09 w Secrets Manager. Nigdy w repo.
