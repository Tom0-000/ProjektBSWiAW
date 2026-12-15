# Dowody spełnienia wymagań

Zasada z checklisty: **czego nie da się pokazać, to się nie liczy.** Każdy wiersz wskazuje
konkretny dowód: test, zrzut z [`img/`](img/), plik z [`scans/`](scans/), wynik komendy
albo link do pipeline'u.

Status: ✅ zrobione, z dowodem (test w CI, kod, wynik skanu, zrzut albo demo na żywo na zaliczeniu) · ⬜ nie zrobione
Osoba: A = aplikacja, B = infrastruktura, C = CI/CD i dokumentacja.

Konwencja nazw zrzutów: `img/<ID>-<krótki-opis>.png`, np. demo na żywo.
Wyniki skanów z workflow „Skany produkcji” (artefakt `scan-results`) wrzucamy do `scans/`.

## Próg 3,0

| ID | Osoba | Jak pokazujemy | Status |
|---|---|---|---|
| W-01 | A | Demo na żywo + `test_W01_*` | ✅ |
| W-02 | A | `test_W02_*` + `SELECT password FROM auth_user LIMIT 1` (prefiks `argon2$argon2id$`) → demo na żywo | ✅ |
| W-03 | A/C | Brak `django.contrib.admin` i seedów; `audit_default_accounts` uruchamiany automatycznie przy każdym wdrożeniu (log joba *Deploy*) + demo na żywo | ✅ |
| W-04 | A/C | `test_W04_*` + ZAP w CI (reguły 10010, 10011, 10054 = FAIL) + demo na żywo z produkcji | ✅ |
| W-05 | A | `test_W05_*` (2 testy) | ✅ |
| W-06 | A | `test_W06_*` | ✅ |
| W-07 | A | `test_W07_*` + demo: zmiana ID w URL → 403 | ✅ |
| W-08 | A | `test_W08_*` + demo: post z `<script>` wyświetla się jako tekst | ✅ |
| W-09 | A | `test_W09_*` + `grep -rn "raw(\|cursor\|extra(" --include=*.py` daje pusty wynik; CodeQL bez alertów SQLi | ✅ |
| W-10 | A | `test_W10_*` + demo: żądanie z pominięciem `maxlength` (curl/DevTools) | ✅ |
| W-11 | B/C | `img/W-11-ssllabs.png` (A/A+), `scans/W-11-https-sslscan.txt` (sslscan + `curl -I http://` → 301/308); smoke test w jobie *Deploy* | ✅ |
| W-12 | C | `.gitignore`, `.env.example`, pre-commit gitleaks, job `gitleaks` w CI (cała historia), push protection | ✅ |
| W-13 | C | [`README`](../README.md), [`architecture`](architecture.md), [`security-decisions`](security-decisions.md), [`cicd`](cicd.md), [`team`](team.md), [`ai-usage`](ai-usage.md) | ✅ |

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
| W-14 | A | `test_W14_*` | ✅ |
| W-15 | A | `test_W15_*` + demo | ✅ |
| W-16 | A/C | `img/W-16-securityheaders.png` + `scans/W-16-W-17-headers-git.txt`; ZAP (10020, 10021 = FAIL) | ✅ |
| W-17 | A/C | `test_W17_*` (404/403 bez stack trace, `/.git/config` → 404, DEBUG wyłączony); `scans/W-16-W-17-headers-git.txt` z produkcji; smoke test w *Deploy*; ZAP (10023, 90022 = FAIL) | ✅ |
| W-18 | A | `test_W18_no_secrets_in_url`; logowanie przez POST, sesja w ciasteczku; ZAP (10024 = FAIL) | ✅ |
| W-19 | B | RDS w prywatnej podsieci, `publicly_accessible=false`, SG wpuszcza 5432 tylko z EC2 ([`database.tf`](../infra/database.tf), [`security_groups.tf`](../infra/security_groups.tf)); z internetu: endpoint wskazuje prywatny adres, połączenie → timeout → [`scans/W-19-rds-niedostepna.txt`](scans/W-19-rds-niedostepna.txt) | ✅ |
| W-20 | B | Konta w bazie z [`init_server.sh`](../deploy/init_server.sh): `migrator` (właściciel schematu, tylko migracje przy wdrożeniu) i `app` (tylko SELECT/INSERT/UPDATE/DELETE, bez DDL i bez uprawnień admina); aplikacja łączy się kontem `app`. Demo na żywo: `\du` i nieudane `CREATE TABLE` jako `app` | ✅ |

| W-21 | C | Każdy PR: CI (testy, w tym testy bezpieczeństwa, pip-audit, gitleaks, Trivy, ZAP) i CodeQL `on: pull_request` → `img/W-21-pr-checks.png` | ✅ |

## Próg 4,0

| ID | Osoba | Jak pokazujemy | Status |
|---|---|---|---|
| W-22 | B | [`alb.tf`](../infra/alb.tf): ALB w 2 strefach, HTTP→HTTPS 301, TLS 1.2/1.3, `drop_invalid_header_fields`; zrzut ALB + target group `healthy` (health check `/healthz`) → `img/W-22-alb-target-group.png` | ✅ |
| W-23 | B | Po stronie bazy `rds.force_ssl=1` (parameter group `secure-forum-pg17`, odrzuca połączenia bez TLS); po stronie aplikacji `POSTGRES_SSLMODE=verify-full` + certyfikat CA Amazon RDS w obrazie ([`Dockerfile`](../Dockerfile)); `SELECT ssl FROM pg_stat_ssl WHERE pid=pg_backend_pid();` → `t` → demo na żywo | ✅ |
| W-24 | C | [`deploy.yml`](../.github/workflows/deploy.yml): automatyczny run po merge do `main` → `img/W-24-deploy-run.png` (CI → Wdrożenie na AWS); krok „Kto wdraża” = `assumed-role/github-actions-deploy` → `img/W-24-kto-wdraza.png`; brak kluczy w repo; [`infra/github-oidc.tf`](../infra/github-oidc.tf) | ✅ |
| W-25 | C | ruleset na `main` → `img/W-25-ruleset-1.png` (aktywny, pusta bypass list, zakaz force push), `img/W-25-ruleset-2.png` (1 akceptacja, odrzucanie starych akceptacji), `img/W-25-ruleset-3.png` (7 wymaganych checków); bezpośredni push właściciela odrzucony → `img/W-25-push-odrzucony.png`; zablokowany merge w praktyce → `img/R-06-czerwony-pr.png` ([instrukcja](github-settings.md)) | ✅ |
| W-26 | C | [`codeql.yml`](../.github/workflows/codeql.yml) + Security → Code scanning: 0 otwartych, 3 alerty Log Injection naprawione → `img/W-26-codeql.png`, `img/W-26-codeql-log-injection.png` | ✅ |
| W-27 | C | Job `SCA (pip-audit)` w CI (demo: Django 4.2 → 95 podatności, merge zablokowany → `img/W-27-pip-audit.png`) + Dependabot: 0 alertów, PR-y z aktualizacjami zmergowane → `img/W-27-dependabot.png` | ✅ |
| W-28 | C | Secret scanning + push protection (`img/W-26-28-code-security.png`, `img/W-26-28-code-security-2.png`) + job `gitleaks` | ✅ |
| W-29 | A | `test_W29_*`; demo: 5 błędnych prób → odpowiedź 429 (django-axes) | ✅ |
| W-30 | A | `test_W30_*`; fragment logu `SECURITY ... login_failed user=... ip=...` (prawdziwe IP zza ALB, bez haseł) | ✅ |
| W-31 | B/C | SG: z internetu tylko 80/443 do ALB, port 8000 tylko z ALB, brak SSH (administracja przez SSM) ([`security_groups.tf`](../infra/security_groups.tf)); nmap z internetu: otwarte tylko 80/443, 22/5432/8000 filtrowane → [`scans/W-31-nmap-top1000.txt`](scans/W-31-nmap-top1000.txt), [`scans/W-31-nmap-wybrane.txt`](scans/W-31-nmap-wybrane.txt) | ✅ |
| W-32 | C | Workflow „Skany produkcji” (15.12): sslscan, nmap, ZAP baseline → [`scans/`](scans/), raport [`W-32-zap-baseline.html`](scans/W-32-zap-baseline.html); analiza znalezisk w [`scans/README.md`](scans/README.md). Dodatkowo ZAP przy każdym PR (job `DAST (ZAP baseline)`) | ✅ |



## Próg 4,5 (elementy rozszerzone)

Wymagane co najmniej 2. Spełnione: R-01, R-02, R-03, R-04, R-05, R-06, R-07, R-09, R-11, R-12 (10 z wymaganych 2).

| ID | Osoba | Jak pokazujemy | Status |
|---|---|---|---|
| R-01 | B | [`waf.tf`](../infra/waf.tf): AWS WAF na ALB, reguły AWS (Common, SQLi) + **własne** `block-scanner-paths` (`/.env`, `/wp-admin`, `/phpmyadmin`…) i `login-rate-limit` (20 żądań do logowania / 5 min / IP). Demo: `curl -i https://forumprojekt2026.com/.env` → `403 Forbidden`, `Server: awselb/2.0` (blokuje WAF, nie Django) → `img/R-01-waf-403.png`; *Sampled requests*: akcja BLOCK regułą `block-scanner-paths` dla `/.env`, `/wp-admin`, `/wp-login.php`, także od prawdziwych skanerów z internetu → `img/R-01-waf-sampled.png` | ✅ |
| R-02 | B | Całe środowisko w Terraformie w [`infra/`](../infra/) (sieć, SG, RDS, EC2, ALB, ACM, Route 53, WAF, CloudWatch, Secrets Manager, rola OIDC); `terraform plan` → *No changes* → demo na żywo | ✅ |
| R-03 | A | `test_R03_*`; demo logowania z kodem TOTP | ✅ |
| R-04 | A | `test_R04_*`; nagłówek `Content-Security-Policy` na produkcji → `img/W-16-securityheaders.png`; reguły ZAP 10038/10055 → FAIL | ✅ |
| R-05 | B | [`logging.tf`](../infra/logging.tf): logi kontenera w CloudWatch Logs `/secure-forum/app` (sterownik `awslogs`, retencja 30 dni), metryka z wpisów `login_failed`, alarm `secure-forum-many-failed-logins` (≥5 w 5 min) z mailem przez SNS. Demo: 5 nieudanych logowań → alarm *In alarm* + mail → `img/R-05-alarm.png` | ✅ |
| R-06 | C | Job `DAST (ZAP baseline)` w `ci.yml`; `deploy` ma `needs: ci` → czerwone CI = brak wdrożenia. Demo: PR z podatnym Django, wymagane checki czerwone, merge zablokowany → `img/R-06-czerwony-pr.png` | ✅ |
| R-07 | C | Job `Obraz (Trivy + non-root)`: kontener działa jako `app (uid=10001)` → `img/R-07-non-root.png`; Trivy: Debian 0, Python 0, Django 4.2 w demo 20 HIGH/CRITICAL → `img/R-07-trivy.png` | ✅ |
| R-08 | C | Wymaga **dwóch** środowisk (staging + produkcja) i akceptacji wdrożenia na produkcję. Mamy tylko `production` (ograniczone do `main`), więc R-08 nie liczymy | ⬜ brak środowiska staging |
| R-09 | B | Hasło główne RDS w Secrets Manager (`manage_master_user_password`). Konfiguracja aplikacji z hasłami (`SECRET_KEY`, hasła `app` i `migrator`) w sekrecie `secure-forum/app-env` ([`secrets.tf`](../infra/secrets.tf)). Serwer pobiera ją przy każdym wdrożeniu rolą IAM instancji ([`render_env.sh`](../deploy/render_env.sh)) i trzyma tylko w RAM (`/run/secure-forum`); na dysku brak plików z hasłami. Dowód: sekret w konsoli + `ls -l /opt/app/.env` → dowiązanie do `/run` → demo na żywo | ✅ |
| R-11 | A | `test_R11_*`; demo timeoutu i ponownego podania hasła | ✅ |
| R-12 | A | [`asvs.md`](asvs.md): samoocena ASVS L1 dla V6, V7, V8 | ✅ |

## Próg 5,0

| ID | Osoba | Jak pokazujemy | Status |
|---|---|---|---|
| P-01 | wszyscy | Raport zespołu partnerskiego w [`pentest/`](pentest/) | ⬜ |
| P-02 | wszyscy | [`pentest-response.md`](pentest-response.md): każde znalezisko poprawione (link do PR) albo zaakceptowane | ⬜ |
| P-03 | wszyscy | Nasz raport dla partnera w [`pentest/`](pentest/) | ⬜ |
