# Dowody spełnienia wymagań

Zasada z checklisty: **czego nie da się pokazać, to się nie liczy.** Każdy wiersz wskazuje
konkretny dowód: test, zrzut z [`img/`](img/), plik z [`scans/`](scans/), wynik komendy
albo link do pipeline'u.

Status: ✅ zrobione i jest dowód · 🟩 zrobione, brakuje zrzutu/pliku dowodu · 🟨 częściowo · ⬜ nie zrobione
Osoba: A = aplikacja, B = infrastruktura, C = CI/CD i dokumentacja.

Konwencja nazw zrzutów: `img/<ID>-<krótki-opis>.png`, np. `img/W-25-branch-protection.png`.
Wyniki skanów z workflow „Skany produkcji” (artefakt `scan-results`) wrzucamy do `scans/`.

## Próg 3,0

| ID | Osoba | Jak pokazujemy | Status |
|---|---|---|---|
| W-01 | A | Demo na żywo + `test_W01_*` | 🟩 |
| W-02 | A | `test_W02_*` + `SELECT password FROM auth_user LIMIT 1` (prefiks `argon2$argon2id$`) → `img/W-02-hash.png` | 🟩 |
| W-03 | A/C | Brak `django.contrib.admin` i seedów; `audit_default_accounts` uruchamiany automatycznie przy każdym wdrożeniu (log joba *Deploy*) + `img/W-03-audit.png` | 🟩 |
| W-04 | A/C | `test_W04_*` + ZAP w CI (reguły 10010, 10011, 10054 = FAIL) + `img/W-04-cookies-devtools.png` z produkcji | 🟩 |
| W-05 | A | `test_W05_*` (2 testy) | 🟩 |
| W-06 | A | `test_W06_*` | 🟩 |
| W-07 | A | `test_W07_*` + demo: zmiana ID w URL → 403 | 🟩 |
| W-08 | A | `test_W08_*` + demo: post z `<script>` wyświetla się jako tekst | 🟩 |
| W-09 | A | `test_W09_*` + `grep -rn "raw(\|cursor\|extra(" --include=*.py` daje pusty wynik; CodeQL bez alertów SQLi | 🟩 |
| W-10 | A | `test_W10_*` + demo: żądanie z pominięciem `maxlength` (curl/DevTools) | 🟩 |
| W-11 | B/C | `img/W-11-ssllabs.png` (A/A+), `scans/W-11-https-sslscan.txt` (sslscan + `curl -I http://` → 301/308); smoke test w jobie *Deploy* | 🟩 |
| W-12 | C | `.gitignore`, `.env.example`, pre-commit gitleaks, job `gitleaks` w CI (cała historia), push protection | ✅ |
| W-13 | C | [`README`](../README.md), [`architecture`](architecture.md), [`security-decisions`](security-decisions.md), [`cicd`](cicd.md), [`team`](team.md), [`ai-usage`](ai-usage.md) | 🟨 brak imion w team.md |

## Wymagania warunkowe (WC)

| ID | Stan |
|---|---|
| WC-01 upload plików | nie dotyczy: aplikacja nie przyjmuje plików |
| WC-02 WebSocket | nie dotyczy: brak WebSocket |
| WC-03 JWT | nie dotyczy: sesje w ciasteczku, bez JWT |
| WC-04 CORS / API z innej domeny | nie dotyczy: brak API wywoływanego z innej domeny |

## Próg 3,5

| ID | Osoba | Jak pokazujemy | Status |
|---|---|---|---|
| W-14 | A | `test_W14_*` | 🟩 |
| W-15 | A | `test_W15_*` + demo | 🟩 |
| W-16 | A/C | `img/W-16-securityheaders.png` + `scans/W-16-W-17-headers-git.txt`; ZAP (10020, 10021 = FAIL) | 🟩 |
| W-17 | A/C | `test_W17_*` (404/403 bez stack trace, `/.git/config` → 404, DEBUG wyłączony); `scans/W-16-W-17-headers-git.txt` z produkcji; smoke test w *Deploy*; ZAP (10023, 90022 = FAIL) | 🟩 |
| W-18 | A | `test_W18_no_secrets_in_url`; logowanie przez POST, sesja w ciasteczku; ZAP (10024 = FAIL) | ✅ |
| W-19 | B | Terraform [`database.tf`](../infra/database.tf): `publicly_accessible=false`, podsieci prywatne bez trasy do internetu, SG `secure-forum-db` tylko z SG aplikacji; `scans/W-19-rds-niedostepna.txt` (nc z internetu → brak połączenia) + `img/W-19-rds-publicly-accessible-no.png` | 🟩 |
| W-20 | B | Konta tworzy [`init_server.sh`](../deploy/init_server.sh): `app` (tylko SELECT/INSERT/UPDATE/DELETE, na nim działa aplikacja) i `migrator` (właściciel schematu, tylko `migrate`). Na serwerze `\du` w psql: `app` bez `SUPERUSER`/`CREATEDB`/`CREATEROLE` → `img/W-20-du.png` | 🟩 |
| W-21 | C | Zakładka *Checks* w dowolnym PR: job „Testy (w tym testy bezpieczeństwa)” → `img/W-21-pr-checks.png` | ✅ |

## Próg 4,0

| ID | Osoba | Jak pokazujemy | Status |
|---|---|---|---|
| W-22 | B | [`alb.tf`](../infra/alb.tf): ALB w 2 strefach, HTTP→HTTPS 301, TLS 1.2/1.3, `drop_invalid_header_fields`; zrzut ALB + target group `healthy` (health check `/healthz`) → `img/W-22-alb-target-group.png` | 🟩 |
| W-23 | B | Po stronie bazy `rds.force_ssl=1` (parameter group `secure-forum-pg17`, odrzuca połączenia bez TLS); po stronie aplikacji `POSTGRES_SSLMODE=verify-full` + certyfikat CA Amazon RDS w obrazie ([`Dockerfile`](../Dockerfile)); `SELECT ssl FROM pg_stat_ssl WHERE pid=pg_backend_pid();` → `t` → `img/W-23-ssl.png` | 🟩 |
| W-24 | C | [`deploy.yml`](../.github/workflows/deploy.yml): run po merge → `img/W-24-deploy-run.png`; krok „Kto wdraża” = `assumed-role/github-actions-deploy`; brak kluczy w repo; [`infra/github-oidc.tf`](../infra/github-oidc.tf) | 🟩 |
| W-25 | C | `img/W-25-branch-protection.png` + `img/W-25-push-odrzucony.png` ([instrukcja](github-settings.md)) | 🟩 |
| W-26 | C | [`codeql.yml`](../.github/workflows/codeql.yml) + Security → Code scanning → `img/W-26-codeql.png` | 🟩 |
| W-27 | C | Job `SCA (pip-audit)` w CI + Dependabot alerts/PR-y → `img/W-27-dependabot.png` | 🟨 otwarte PR-y Dependabota |
| W-28 | C | Secret scanning + push protection (`img/W-26-28-code-security.png`) + job `gitleaks` | 🟩 |
| W-29 | A | `test_W29_*`; demo: 5 błędnych prób → odpowiedź 429 (django-axes) | ✅ |
| W-30 | A | `test_W30_*`; fragment logu `SECURITY ... login_failed user=... ip=...` (prawdziwe IP zza ALB, bez haseł) | 🟩 |
| W-31 | B/C | [`security_groups.tf`](../infra/security_groups.tf): z internetu tylko 80/443 na ALB, EC2 tylko port 8000 z ALB, brak reguły dla 22 (administracja przez SSM Session Manager); EC2 z wymuszonym IMDSv2 i szyfrowanym dyskiem; zrzut SG → `img/W-31-security-groups.png`; `scans/W-31-nmap-top1000.txt` i `scans/W-31-nmap-wybrane.txt` (otwarte tylko 80/443) | 🟩 |
| W-32 | C | `scans/` z workflow „Skany produkcji”: nmap, sslscan, ZAP baseline (`W-32-zap-baseline.html`) + ZAP przy każdym PR | 🟨 skany produkcji do uruchomienia |

## Próg 4,5 (elementy rozszerzone)

Wymagane co najmniej 2. Spełnione: R-01, R-02, R-03, R-04, R-05, R-06, R-07, R-09, R-11, R-12 (10 z wymaganych 2).

| ID | Osoba | Jak pokazujemy | Status |
|---|---|---|---|
| R-01 | B | [`waf.tf`](../infra/waf.tf): AWS WAF na ALB, reguły AWS (Common, SQLi) + **własne** `block-scanner-paths` (`/.env`, `/wp-admin`, `/phpmyadmin`…) i `login-rate-limit` (20 żądań do logowania / 5 min / IP). Demo: `curl -i https://forumprojekt2026.com/.env` → `403 Forbidden`, `Server: awselb/2.0` (blokuje WAF, nie Django) → `img/R-01-waf-403.png` + *Sampled requests* w konsoli WAF → `img/R-01-waf-sampled.png` | 🟩 |
| R-02 | B | Całe środowisko w Terraformie w [`infra/`](../infra/) (sieć, SG, RDS, EC2, ALB, ACM, Route 53, WAF, CloudWatch, Secrets Manager, rola OIDC); `terraform plan` → *No changes* → `img/R-02-terraform-plan.png` | 🟩 |
| R-03 | A | `test_R03_*`; demo logowania z kodem TOTP | ✅ |
| R-04 | A | `test_R04_*`; nagłówek `Content-Security-Policy` na produkcji → `img/R-04-securityheaders.png`; reguły ZAP 10038/10055 → FAIL | 🟩 |
| R-05 | B | [`logging.tf`](../infra/logging.tf): logi kontenera w CloudWatch Logs `/secure-forum/app` (sterownik `awslogs`, retencja 30 dni), metryka z wpisów `login_failed`, alarm `secure-forum-many-failed-logins` (≥5 w 5 min) z mailem przez SNS. Demo: 5 nieudanych logowań → alarm *In alarm* + mail → `img/R-05-cloudwatch-logs.png`, `img/R-05-alarm.png` | 🟩 |
| R-06 | C | Job `DAST (ZAP baseline)` w `ci.yml`; `deploy` ma `needs: ci` → czerwony ZAP = brak wdrożenia. Demo: PR psujący nagłówek (np. usunięcie `X_FRAME_OPTIONS`) → czerwony check | ✅ |
| R-07 | C | Job `Obraz (Trivy + non-root)`: log Trivy + „Kontener działa jako: app (uid=10001)” → `img/R-07-trivy.png` | ✅ |
| R-08 | C | Wymaga **dwóch** środowisk (staging + produkcja) i akceptacji wdrożenia na produkcję. Mamy tylko `production` (ograniczone do `main`), więc R-08 nie liczymy | ⬜ brak środowiska staging |
| R-09 | B | Hasło główne RDS w Secrets Manager (`manage_master_user_password`). Konfiguracja aplikacji z hasłami (`SECRET_KEY`, hasła `app` i `migrator`) w sekrecie `secure-forum/app-env` ([`secrets.tf`](../infra/secrets.tf)). Serwer pobiera ją przy każdym wdrożeniu rolą IAM instancji ([`render_env.sh`](../deploy/render_env.sh)) i trzyma tylko w RAM (`/run/secure-forum`); na dysku brak plików z hasłami. Dowód: sekret w konsoli + `ls -l /opt/app/.env` → dowiązanie do `/run` → `img/R-09-secrets-manager.png` | 🟩 |
| R-11 | A | `test_R11_*`; demo timeoutu i ponownego podania hasła | ✅ |
| R-12 | A | [`asvs.md`](asvs.md): samoocena ASVS L1 dla V6, V7, V8 | ✅ |

## Próg 5,0

| ID | Osoba | Jak pokazujemy | Status |
|---|---|---|---|
| P-01 | wszyscy | Raport zespołu partnerskiego w [`pentest/`](pentest/) | ⬜ |
| P-02 | wszyscy | [`pentest-response.md`](pentest-response.md): każde znalezisko poprawione (link do PR) albo zaakceptowane | ⬜ |
| P-03 | wszyscy | Nasz raport dla partnera w [`pentest/`](pentest/) | ⬜ |
