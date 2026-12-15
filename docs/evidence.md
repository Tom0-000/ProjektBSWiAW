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
| W-11 | B/C | `img/W-11-ssllabs.png` (A/A+), `scans/W-11-https-sslscan.txt` (sslscan + `curl -I http://` → 301/308); smoke test w jobie *Deploy* | 🟩 brakuje zrzutu SSL Labs (sslscan ✅) |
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
| W-16 | A/C | `img/W-16-securityheaders.png` + `scans/W-16-W-17-headers-git.txt`; ZAP (10020, 10021 = FAIL) | 🟩 brakuje zrzutu securityheaders (nagłówki ✅ w scans/) |
| W-17 | A/C | `test_W17_*` (404/403 bez stack trace, `/.git/config` → 404, DEBUG wyłączony); `scans/W-16-W-17-headers-git.txt` z produkcji; smoke test w *Deploy*; ZAP (10023, 90022 = FAIL) | ✅ |
| W-18 | A | `test_W18_no_secrets_in_url`; logowanie przez POST, sesja w ciasteczku; ZAP (10024 = FAIL) | ✅ |
| W-19 | B | Terraform `publicly_accessible=false` + SG; `scans/W-19-rds-niedostepna.txt` (nc z internetu → brak połączenia) | ✅ |
| W-20 | B | `\du` w psql: użytkownik aplikacji bez `SUPERUSER`/`CREATEDB`/`CREATEROLE` → `img/W-20-du.png` | 🟩 |
| W-21 | C | Zakładka *Checks* w dowolnym PR: job „Testy (w tym testy bezpieczeństwa)” → `img/W-21-pr-checks.png` | ✅ |

## Próg 4,0

| ID | Osoba | Jak pokazujemy | Status |
|---|---|---|---|
| W-22 | B | Zrzut ALB + target group (health check `/healthz`) | 🟩 |
| W-23 | B | `sslmode=verify-full` + `SELECT ssl FROM pg_stat_ssl WHERE pid=pg_backend_pid();` → `t` | 🟩 |
| W-24 | C | [`deploy.yml`](../.github/workflows/deploy.yml): run po merge → `img/W-24-deploy-run.png`; krok „Kto wdraża” = `assumed-role/github-actions-deploy`; brak kluczy w repo; [`infra/github-oidc.tf`](../infra/github-oidc.tf) | 🟩 |
| W-25 | C | `img/W-25-branch-protection.png` + `img/W-25-push-odrzucony.png` ([instrukcja](github-settings.md)) | 🟩 |
| W-26 | C | [`codeql.yml`](../.github/workflows/codeql.yml) + Security → Code scanning → `img/W-26-codeql.png` | 🟩 brakuje zrzutu Code scanning (alert Log Injection ✅) |
| W-27 | C | Job `SCA (pip-audit)` w CI + Dependabot alerts/PR-y → `img/W-27-dependabot.png` | ✅ |
| W-28 | C | Secret scanning + push protection (`img/W-26-28-code-security.png`) + job `gitleaks` | 🟩 |
| W-29 | A | `test_W29_*`; demo: 5 błędnych prób → odpowiedź 429 (django-axes) | ✅ |
| W-30 | A | `test_W30_*`; fragment logu `SECURITY ... login_failed user=... ip=...` (prawdziwe IP zza ALB, bez haseł) | 🟩 |
| W-31 | B/C | Zrzut SG; `scans/W-31-nmap-top1000.txt` i `scans/W-31-nmap-wybrane.txt` (otwarte tylko 80/443, 22 zamknięty/filtrowany) | ✅ |
| W-32 | C | `scans/` z workflow „Skany produkcji” (15.12): nmap, sslscan, ZAP baseline (`W-32-zap-baseline.html`) + ZAP przy każdym PR. Analiza znalezisk w [`scans/README.md`](scans/README.md) | ✅ |

## Próg 4,5 (elementy rozszerzone)

Wymagane co najmniej 2. Spełnione: R-02, R-03, R-04, R-06, R-07, R-11, R-12 (7 z wymaganych 2).

| ID | Osoba | Jak pokazujemy | Status |
|---|---|---|---|
| R-01 | B | AWS WAF + własna reguła, demo zablokowanego ataku (zrzut z WAF sampled requests) | ⬜ |
| R-02 | B | Cały Terraform w [`infra/`](../infra/), `terraform plan` bez zmian | 🟩 |
| R-03 | A | `test_R03_*`; demo logowania z kodem TOTP | ✅ |
| R-04 | A | `test_R04_*`; nagłówek `Content-Security-Policy` na produkcji → `img/R-04-securityheaders.png`; reguły ZAP 10038/10055 → FAIL | 🟩 |
| R-05 | B | CloudWatch Logs + alarm na serię nieudanych logowań | ⬜ |
| R-06 | C | Job `DAST (ZAP baseline)` w `ci.yml`; `deploy` ma `needs: ci` → czerwony ZAP = brak wdrożenia. Demo: PR psujący nagłówek (np. usunięcie `X_FRAME_OPTIONS`) → czerwony check | ✅ |
| R-07 | C | Job `Obraz (Trivy + non-root)`: log Trivy + „Kontener działa jako: app (uid=10001)” → `img/R-07-trivy.png` | ✅ |
| R-08 | C | Wymaga **dwóch** środowisk (staging + produkcja) i akceptacji wdrożenia na produkcję. Mamy tylko `production` (ograniczone do `main`), więc R-08 nie liczymy | ⬜ brak środowiska staging |
| R-09 | B | Hasło główne RDS w Secrets Manager (`manage_master_user_password`), odczyt rolą instancji w `init_server.sh`. Aplikacja czyta jednak hasła z `.env` na dysku, więc R-09 tylko częściowo | 🟨 Secrets Manager tylko dla hasła głównego RDS |
| R-11 | A | `test_R11_*`; demo timeoutu i ponownego podania hasła | ✅ |
| R-12 | A | [`asvs.md`](asvs.md): samoocena ASVS L1 dla V6, V7, V8 | ✅ |

## Próg 5,0

| ID | Osoba | Jak pokazujemy | Status |
|---|---|---|---|
| P-01 | wszyscy | Raport zespołu partnerskiego w [`pentest/`](pentest/) | ⬜ |
| P-02 | wszyscy | [`pentest-response.md`](pentest-response.md): każde znalezisko poprawione (link do PR) albo zaakceptowane | ⬜ |
| P-03 | wszyscy | Nasz raport dla partnera w [`pentest/`](pentest/) | ⬜ |
