# GitHub: jak pracować i jak przekazać projekt osobie od AWS

Repozytorium: https://github.com/Tom0-000/ProjektBSWiAW (publiczne).

## 1. Jednorazowa konfiguracja (każda osoba)

```bash
git clone https://github.com/Tom0-000/ProjektBSWiAW.git
cd ProjektBSWiAW
git config user.name  "Imię Nazwisko"
git config user.email "adres-zapisany-na-githubie@example.com"
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt -r requirements-dev.txt
pip install pre-commit && pre-commit install           # gitleaks blokuje commit z sekretem
pytest                                                  # ma być zielono
```

Osoba, która nie jest właścicielem repo, musi dostać zaproszenie:
`Settings → Collaborators → Add people` (robi je właściciel, czyli Tom0-000).

## 2. Codzienna praca (nikt nie pushuje do `main`)

```bash
git switch main && git pull                  # zawsze zaczynamy od świeżego main
git switch -c feature/krotki-opis            # nowa gałąź, np. feature/aws-rds
# ...zmiany...
pytest                                       # przed commitem
git add <konkretne pliki>                    # NIE `git add .` bez sprawdzenia git status
git status                                   # upewnij się, że nie ma .env, *.tfstate, *.pem
git commit -m "Krótki opis zmiany"
git push -u origin feature/krotki-opis
```

Potem na GitHubie: **Compare & pull request**, uzupełnij szablon, wskaż recenzenta.
Merge dopiero po 1 akceptacji i zielonym CI (Actions). Po merge:
`git switch main && git pull && git branch -d feature/krotki-opis`.

Konflikty: `git switch feature/x && git merge main`, popraw pliki z markerami `<<<<<<<`,
`git add` i `git commit`.

## 3. Czego nigdy nie commitować

`.env`, `*.tfstate`, `*.tfvars`, klucze `*.pem`/`*.key`, hasła, klucze AWS. Repo jest
publiczne, więc wyciek jest natychmiastowy. Jeśli sekret jednak trafi do gita: **od razu
go unieważnij/zmień** (usunięcie commita nie wystarcza, bo został w historii), dopiero potem
czyść historię.

## 4. Przekazanie projektu osobie, która stawia go na AWS

> **Aktualizacja (osoba B):** poniżej jest pierwotny plan przekazania. Faktyczne wdrożenie
> opisuje [`infra/README.md`](../infra/README.md): zamiast Caddy jest load balancer AWS
> (`DJANGO_TRUSTED_PROXY_COUNT=1`, zmienna `DOMAIN` nie jest już potrzebna), `.env` tworzy
> skrypt `deploy/init_server.sh`, a hasła są w AWS Secrets Manager (R-09).

Co ma zrobić ta osoba (szczegóły zasobów: [`deploy-aws.md`](deploy-aws.md)):

1. Dostać zaproszenie do repo, sklonować je (pkt 1) i **pracować na własnej gałęzi**:
   `git switch -c feature/aws-infra`. Terraform trafia do katalogu `infra/`.
2. Zbudować infrastrukturę: VPC, EC2 (SSM, bez SSH), RDS bez publicznego IP, ALB + ACM, WAF.
3. Na serwerze (EC2, przez SSM Session Manager) pobrać kod z publicznego repo:

```bash
sudo dnf install -y docker git && sudo systemctl enable --now docker
git clone https://github.com/Tom0-000/ProjektBSWiAW.git app && cd app
cp .env.example .env && nano .env
```

4. Uzupełnić `.env` **tylko na serwerze** (nigdy w repo):

| Zmienna | Wartość |
|---|---|
| `DJANGO_SECRET_KEY` | wygenerowana: `python -c "import secrets; print(secrets.token_urlsafe(50))"` |
| `DJANGO_DEBUG` | `False` |
| `DJANGO_ALLOWED_HOSTS` | domena aplikacji |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | `https://<domena>` |
| `DJANGO_SSL_REDIRECT` | `True` (za ALB: pamiętaj o wyjątku `/healthz`, już jest w ustawieniach) |
| `DJANGO_HSTS_SECONDS` | np. `31536000` po sprawdzeniu, że HTTPS działa |
| `DJANGO_TRUSTED_PROXY_COUNT` | `1` za samym Caddy lub samym ALB, `2` za ALB + Caddy. **Bez tego logi i blokada brute force widzą IP load balancera** |
| `POSTGRES_HOST/PORT/DB/USER/PASSWORD` | dane RDS (konto `app` z samym DML) |
| `POSTGRES_SSLMODE` | `verify-full` + certyfikat CA RDS (W-23) |
| `DOMAIN` | domena dla Caddy |

5. Uruchomić i zmigrować bazę (nowe tabele: axes, django-otp):

```bash
docker compose -f docker-compose.prod.yml up -d --build
docker compose -f docker-compose.prod.yml exec app python manage.py migrate
docker compose -f docker-compose.prod.yml exec app python manage.py audit_default_accounts
```

Uwaga: `migrate` ma używać konta `migrator`, a aplikacja na co dzień konta `app` (W-20).

6. Aktualizacja po merge do `main`: na serwerze `git pull` i ponownie
   `docker compose -f docker-compose.prod.yml up -d --build` + `migrate`
   (docelowo robi to pipeline, W-24).
7. Health check dla ALB: `GET /healthz` → `200 ok`.
8. Po obronie: `terraform destroy`, żeby nie płacić za zasoby.

## 5. Gdzie sprawdzić, czy wszystko działa

- Zakładka **Actions**: testy, gitleaks (zielone).
- Zakładka **Settings → Branches**: reguła ochrony `main`.
- `docs/evidence.md`: każdy punkt ma mieć dowód (zrzut, wynik komendy, link).
