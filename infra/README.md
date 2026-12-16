# Infrastruktura AWS (Terraform)

```
Internet -> ALB (HTTPS, certyfikat ACM; HTTP 301 -> HTTPS)
              -> EC2 (Docker, gunicorn :8000, tylko z ALB; bez SSH, dostęp przez SSM)
                   -> RDS PostgreSQL 17 (podsieci prywatne, bez publicznego IP, wymuszony TLS)
```

| Plik | Co tworzy | Wymagania |
|---|---|---|
| `network.tf` | VPC, 2 podsieci publiczne + 2 prywatne | W-19, W-22 |
| `security_groups.tf` | ALB: 80/443 z internetu; EC2: 8000 tylko z ALB; RDS: 5432 tylko z EC2; brak portu 22 | W-19, W-31 |
| `database.tf` | RDS z hasłem w Secrets Manager, `rds.force_ssl=1` | W-19, W-23, R-09 |
| `compute.tf` | EC2 z rolą SSM, IMDSv2, szyfrowany dysk | W-31 |
| `alb.tf` | Load balancer, health check `/healthz`, TLS 1.2/1.3 | W-11, W-22 |
| `dns_tls.tf` | Certyfikat ACM, rekordy domeny | W-11 |
| `github-oidc.tf` | Rola dla GitHub Actions bez kluczy (autor: osoba C) | W-24 |
| `waf.tf` | AWS WAF na ALB: reguły AWS (common, SQLi) + 2 własne (ścieżki skanerów, limit logowań) | R-01 |
| `logging.tf` | Logi aplikacji w CloudWatch, metryka nieudanych logowań, alarm e-mail | R-05 |
| `secrets.tf` | Sekret z konfiguracją aplikacji, odczyt przez rolę EC2 | R-09 |

Stan Terraform (`*.tfstate`) zostaje **tylko na komputerze osoby B** i nie trafia do repo (`.gitignore`).

---

## Krok 0: narzędzia (raz)

```powershell
winget install Amazon.AWSCLI
winget install Hashicorp.Terraform
# nowe okno PowerShella
aws configure          # klucze użytkownika IAM "terraform", region eu-central-1, format json
aws sts get-caller-identity
```

## Krok 1: domena

**Route 53 → Registered domains → Register domains.** Po zakupie kliknij link w mailu weryfikacyjnym.
Rejestracja trwa od kilku minut do godziny. Gotowe, gdy w *Route 53 → Hosted zones* widać strefę domeny.

Jeśli kupujesz gdzie indziej, ustaw `create_hosted_zone = true` i postępuj według kroku 3b.

## Krok 2: kod aplikacji na main

Zanim postawisz serwer, w `main` muszą być zmiany z tej paczki (health check, Dockerfile, skrypty z `deploy/`).
Zrób PR z gałęzi `infra/aws`, poczekaj na review i zielone CI, zmerguj.

## Krok 3: Terraform

```powershell
cd infra
copy terraform.tfvars.example terraform.tfvars   # uzupełnij domenę i login/repo
terraform init
terraform plan          # przeczytaj, co powstanie
terraform apply         # wpisz: yes   (~10–15 min, najdłużej RDS)
terraform output        # zapisz wartości, przydadzą się dalej
```

**3b. Domena spoza Route 53 (`create_hosted_zone = true`):**
```powershell
terraform apply -target="aws_route53_zone.new"
terraform output name_servers   # te 4 serwery wpisz u rejestratora jako NS
terraform apply                 # walidacja certyfikatu ruszy po propagacji NS
```

## Krok 4: serwer (przeglądarka, bez SSH)

Konsola AWS → **EC2 → Instances** → `secure-forum-app` → **Connect → Session Manager → Connect**.

```bash
sudo -i
cat /var/log/bootstrap-done                       # "bootstrap OK" = Docker zainstalowany
git clone https://github.com/<login>/<repo>.git /opt/app
cd /opt/app
DOMAIN=<domena> RDS_HOST=<rds_endpoint> SECRET_ARN=<rds_master_secret_arn> bash deploy/init_server.sh
bash deploy/deploy.sh          # pierwsze wdrożenie ręcznie
```

`init_server.sh` uruchamiasz **tylko raz**. Tworzy konta bazy `migrator`/`app` i plik `.env` z losowymi hasłami.

Po 1–2 minutach: **EC2 → Target groups → secure-forum-app → Targets** powinno pokazywać `healthy`.
Wtedy wejdź na `https://<domena>`.

## Krok 5: automatyczny deploy (W-24)

Workflow `.github/workflows/deploy.yml` (osoba C) używa środowiska GitHub `production`.
GitHub → repo → **Settings → Environments → production** (utwórz, jeśli go nie ma):
- *Environment secrets*: `AWS_DEPLOY_ROLE_ARN` = output `github_deploy_role_arn`
- *Repository variables* (Settings → Secrets and variables → Actions → Variables, nie environment variables, bo „Skany produkcji” nie działają w środowisku `production`): `AWS_REGION` = `eu-central-1`, `EC2_INSTANCE_ID` = output `instance_id`, `DOMAIN` = Twoja domena
- *Deployment branches*: tylko `main`

Od teraz każdy merge do `main` po zielonym CI wdraża się sam (zakładka Actions → *Deploy*).
Migracje idą kontem `migrator` (z `/opt/app/.env.migrator`), aplikacja działa kontem `app`.

## Krok 6: WAF, centralne logi i Secrets Manager (R-01, R-05, R-09)

1. W `terraform.tfvars` dopisz `alert_email = "twoj@email"`.
2. `terraform apply`. Plan ma tylko **dodawać** zasoby (WAF, grupa logów, alarm, SNS), bez `destroy`.
3. Kliknij **Confirm subscription** w mailu od *AWS Notifications*, inaczej alarm nie wyśle maila.
4. Dopiero potem zmerguj PR ze zmienionym `docker-compose.prod.yml` (sterownik `awslogs`).
   Kolejność jest ważna: bez grupy logów i uprawnień z kroku 2 kontener nie wystartuje.

**Demo R-01** (403 z WAF, żądanie nie dociera do Django):
```powershell
curl.exe -i https://<domena>/.env
curl.exe -i "https://<domena>/?q=1%27%20OR%20%271%27=%271"
```
Konsola: **WAF & Shield → Web ACLs** (region Frankfurt) → `secure-forum-waf` → *Sampled requests*.

**Demo R-05:** 5 nieudanych logowań w ciągu 5 minut (różne loginy, bo axes blokuje parę IP+login)
→ po kilku minutach alarm `secure-forum-many-failed-logins` w stanie *In alarm* i mail.
Logi: **CloudWatch → Log groups → /secure-forum/app** (filtr `login_failed`).

**R-09: przeniesienie haseł do Secrets Manager** (jednorazowo na serwerze, po merge PR):
```bash
sudo -i
cd /opt/app
bash deploy/migrate_env_to_secrets.sh
ls -l .env .env.migrator     # dowiązania do /run/secure-forum (RAM), nie pliki na dysku
```
Od tej pory każde wdrożenie najpierw uruchamia `deploy/render_env.sh`, który pobiera konfigurację
z Secrets Manager przez rolę IAM serwera i zapisuje ją tylko w pamięci RAM.

## Dowody do `docs/evidence.md`

| Wymaganie | Komenda / zrzut |
|---|---|
| W-11 | ssllabs.com/ssltest dla domeny; `curl -I http://<domena>` → `301` na https |
| W-16 | securityheaders.com; `curl -I https://<domena>` |
| W-17 | `curl -I https://<domena>/.git/config` → 404 |
| W-19 | RDS w konsoli: *Publicly accessible: No*; `Test-NetConnection <rds_endpoint> -Port 5432` z domu → nie łączy |
| W-20 | na serwerze: `docker run --rm -it postgres:17-alpine psql "host=<rds> user=migrator dbname=app sslmode=require" -c '\du'` |
| W-22 | zrzut ALB i Target group |
| W-23 | `rds.force_ssl=1` w parameter group + `POSTGRES_SSLMODE=verify-full` w `.env` |
| W-24 | zakładka Actions → udany *Deploy* |
| W-31 | zrzut security groups (brak 22, EC2 tylko z ALB) |
| W-32 | `nmap -Pn <domena>` → tylko 80 i 443 |
| R-01 | `curl.exe -i https://<domena>/.env` → 403 + zrzut *Sampled requests* w WAF |
| R-05 | zrzut grupy logów z wpisami `login_failed` + alarm *In alarm* + mail |
| R-09 | Secrets Manager: sekret `secure-forum/app-env` + polityka roli EC2; na serwerze `ls -l /opt/app/.env` → dowiązanie do `/run` |

## Sprzątanie po obronie

```powershell
terraform destroy
```
Usuń też użytkownika IAM `terraform` i jego klucze.
