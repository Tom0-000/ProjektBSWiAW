# Dowody spełnienia wymagań

Zasada z checklisty: **czego nie da się pokazać, to się nie liczy.** Każdy wiersz ma
wskazywać konkretny dowód: test, zrzut z `docs/img/`, wynik komendy albo link do pipeline'u.

Status: ⬜ do zrobienia · 🟨 w toku · ✅ gotowe

## Próg 3,0

| ID | Wymaganie | Jak pokazujemy | Status |
|---|---|---|---|
| W-01 | Rejestracja, logowanie, wylogowanie, CRUD postów i komentarzy | Demo na żywo + `test_W01_*` | 🟨 |
| W-02 | Argon2id | `test_W02_*` + `SELECT password FROM auth_user LIMIT 1` (prefiks `argon2$argon2id$`) | 🟨 |
| W-03 | Brak domyślnych kont | Brak `django.contrib.admin` i seedów; `python manage.py audit_default_accounts` na produkcji (zrzut) | 🟨 |
| W-04 | Secure, HttpOnly, SameSite | `test_W04_*` + zrzut DevTools → Application → Cookies na produkcji | 🟨 |
| W-05 | Nowa sesja po logowaniu, wylogowanie po stronie serwera | `test_W05_*` (2 testy) | 🟨 |
| W-06 | CSRF, brak zmian przez GET | `test_W06_*` | 🟨 |
| W-07 | Autoryzacja na serwerze | `test_W07_*` + demo: zmiana ID w URL → 403 | 🟨 |
| W-08 | XSS | `test_W08_*` + demo: post z `<script>` wyświetla się jako tekst | 🟨 |
| W-09 | SQLi: ORM | `test_W09_*` + `grep -rn "raw(\|cursor\|extra(" --include=*.py` daje pusty wynik | 🟨 |
| W-10 | Walidacja serwerowa | `test_W10_*` + demo: wysłanie żądania z pominięciem `maxlength` w przeglądarce (curl/DevTools) | 🟨 |
| W-11 | Domena, HTTPS, HTTP→HTTPS | Zrzut SSL Labs (ocena A/A+), `sslscan <domena>`, `curl -I http://<domena>` → 308 | ⬜ |
| W-12 | Sekrety poza repo i historią | `.gitignore`, job `gitleaks` w CI (cała historia) | 🟨 |
| W-13 | Dokumentacja | README + `docs/` | 🟨 |

## Próg 3,5

| ID | Jak pokazujemy | Status |
|---|---|---|
| W-14 | `test_W14_*` | 🟨 |
| W-15 | `test_W15_*` + demo | 🟨 |
| W-16 | securityheaders.com (zrzut) + `curl -I https://<domena>` | ⬜ |
| W-17 | `curl https://<domena>/.git/config` → 404; strona 404/500 bez stack trace; `DEBUG=False` | ⬜ |
| W-18 | Brak tokenów i haseł w URL: logowanie przez POST, sesja w ciasteczku | ⬜ |
| W-19 | RDS: `publicly_accessible=false`, SG tylko z SG aplikacji (zrzut z konsoli/Terraform) + `nc -vz <rds-endpoint> 5432` z internetu → timeout | ⬜ |
| W-20 | `\du` w psql: użytkownik aplikacji bez `SUPERUSER`/`CREATEDB`/`CREATEROLE` | ⬜ |
| W-21 | Zakładka Actions: CI przy PR, testy `test_W*` | 🟨 |

## Próg 4,0 i wyżej

Uzupełniamy według [`plan.md`](plan.md).

## Dowody po stronie aplikacji (Osoba A)

| ID | Dowód | Status |
|---|---|---|
| W-17 | `test_W17_*` (404/403 bez stack trace, `/.git/config` → 404, DEBUG wyłączony) | ✅ kod, ⬜ zrzut z produkcji |
| W-18 | `test_W18_no_secrets_in_url` | ✅ |
| W-29 | `test_W29_*`; demo: 5 błędnych prób → odpowiedź 429 | ✅ |
| W-30 | `test_W30_*`; fragment logu `SECURITY ... login_failed user=... ip=...` | ✅ kod, ⬜ fragment logu z produkcji za ALB |
| R-03 | `test_R03_*`; demo logowania z kodem TOTP | ✅ |
| R-04 | `test_R04_*`; nagłówek `Content-Security-Policy` na produkcji | ✅ kod, ⬜ zrzut securityheaders.com |
| R-11 | `test_R11_*` | ✅ |
| R-12 | [`asvs.md`](asvs.md) | ✅ |

