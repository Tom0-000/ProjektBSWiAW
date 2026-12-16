# Secure Forum

Prosta aplikacja społecznościowa (posty i komentarze) zbudowana tak, żeby pokazać
bezpieczne wytwarzanie i wdrażanie oprogramowania. Projekt zaliczeniowy oparty na checkliście
(OWASP ASVS 5.0, OWASP CI/CD Top 10, CIS AWS).

**Adres:** https://forumprojekt2026.com

## Spis treści

- [Co potrafi aplikacja](#co-potrafi-aplikacja)
- [Technologie](#technologie)
- [Architektura](#architektura)
- [Zabezpieczenia](#zabezpieczenia)
- [Uruchomienie lokalne](#uruchomienie-lokalne)
- [Testy](#testy)
- [CI/CD](#cicd)
- [Wdrożenie na AWS](#wdrożenie-na-aws)
- [Struktura repozytorium](#struktura-repozytorium)
- [Zasady pracy](#zasady-pracy)
- [Znane ograniczenia](#znane-ograniczenia)
- [Prezentacja](#prezentacja)
- [Dokumentacja i zespół](#dokumentacja-i-zespół)

## Co potrafi aplikacja

- rejestracja, logowanie i wylogowanie,
- posty i komentarze: każdy je czyta, a dodaje tylko zalogowany,
- edycja i usuwanie wyłącznie własnych treści,
- zmiana hasła i adresu e-mail,
- opcjonalne logowanie dwuskładnikowe (TOTP, aplikacja w telefonie).

## Technologie

| Warstwa | Technologia |
|---|---|
| Aplikacja | Python 3.13, Django 5.2 LTS, gunicorn |
| Baza | PostgreSQL (Amazon RDS), lokalnie PostgreSQL w Dockerze lub SQLite |
| Biblioteki bezpieczeństwa | django-axes, django-otp, django-csp, Argon2 |
| Chmura | AWS: Route 53, WAF, ALB, EC2, RDS, Secrets Manager, CloudWatch |
| Infrastruktura | Terraform |
| CI/CD | GitHub Actions, wdrożenie przez OIDC i SSM |

## Architektura

```mermaid
flowchart LR
    U[Użytkownik] -- HTTPS --> WAF[AWS WAF] --> ALB[ALB + certyfikat ACM]
    ALB -- tylko z ALB --> EC2[EC2: Docker, Django]
    EC2 -- TLS verify-full --> RDS[(RDS PostgreSQL<br/>bez publicznego IP)]
    EC2 -.-> SM[Secrets Manager]
    EC2 -.-> CW[CloudWatch Logs + alarm]
    GH[GitHub Actions] -. OIDC i SSM .-> EC2
```

Szczegóły: [docs/architecture.md](docs/architecture.md).

## Zabezpieczenia

| Obszar | Rozwiązanie |
|---|---|
| Hasła | Argon2id, minimum 8 znaków, odrzucanie popularnych haseł |
| Sesje | w bazie danych, nowy identyfikator po zalogowaniu, 30 min bezczynności, maksymalnie 8 h |
| Ciasteczka | `Secure`, `HttpOnly`, `SameSite` |
| Brute force | po 5 błędnych próbach blokada pary IP + login na 15 min |
| Ataki na formularze | token CSRF, zmiany danych tylko przez POST |
| Dostęp do danych | sprawdzanie autora po stronie serwera (cudzy post daje 403) |
| XSS i SQL injection | autoescape w szablonach, ORM, CSP bez `unsafe-inline` |
| Logi | logowania, odmowy dostępu, blokady i zmiany konta, bez haseł i kodów |
| Sieć | HTTPS, baza niedostępna z internetu, brak portu SSH, WAF |
| Sekrety | poza repozytorium (Secrets Manager), skanowane przez gitleaks |

Uzasadnienia: [docs/security-decisions.md](docs/security-decisions.md).
Samoocena ASVS: [docs/asvs.md](docs/asvs.md).

## Uruchomienie lokalne

Potrzebny jest Git oraz Docker Desktop (albo Python 3.13).

```bash
git clone https://github.com/Tom0-000/ProjektBSWiAW.git
cd ProjektBSWiAW
```

### Z Dockerem

```bash
cp .env.example .env          # uzupełnij DJANGO_SECRET_KEY i POSTGRES_PASSWORD
docker compose up --build
```

Aplikacja działa pod http://localhost:8000, a migracje bazy wykonują się same.
Zatrzymanie: `docker compose down`.

### Bez Dockera (SQLite)

Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt -r requirements-dev.txt
$env:DJANGO_DEBUG = "True"
python manage.py migrate
python manage.py runserver
```

Linux i macOS:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
DJANGO_DEBUG=True python manage.py migrate
DJANGO_DEBUG=True python manage.py runserver
```

## Testy

```bash
python -m pytest        # wszystkie testy
python -m pytest -v -k W07   # testy jednego wymagania
```

Testy nie wymagają Dockera ani działającej aplikacji. W nazwach mają numery wymagań
(np. `test_W07_...`), więc są jednocześnie dowodami na ich spełnienie.

## CI/CD

| Kiedy | Co się dzieje |
|---|---|
| Przed commitem | gitleaks (pre-commit) |
| Pull request | testy, pip-audit, gitleaks, Trivy i kontrola non-root, ZAP, CodeQL |
| Merge do `main` | ponowne CI, potem automatyczne wdrożenie na AWS |
| Co tydzień | skany produkcji (nmap, sslscan, ZAP) i propozycje aktualizacji od Dependabota |

Czerwony wynik blokuje scalenie i wdrożenie. Szczegóły: [docs/cicd.md](docs/cicd.md).

## Wdrożenie na AWS

1. `terraform apply` w [`infra/`](infra/) tworzy całą infrastrukturę.
2. Jednorazowe przygotowanie serwera skryptami z [`deploy/`](deploy/).
3. Kolejne wersje wdrażają się same po scaleniu do `main`.

Instrukcja krok po kroku: [infra/README.md](infra/README.md).
Uwaga: zasoby AWS kosztują, po zakończeniu projektu trzeba wykonać `terraform destroy`.

## Struktura repozytorium

| Folder | Zawartość |
|---|---|
| `accounts/` | konta, logowanie, MFA, logi bezpieczeństwa |
| `posts/` | posty i komentarze |
| `config/` | ustawienia Django, adresy, health check |
| `templates/`, `static/` | strony HTML, CSS i JavaScript |
| `tests/` | testy bezpieczeństwa |
| `infra/` | Terraform |
| `deploy/` | skrypty wdrożeniowe |
| `.github/`, `.zap/` | pipeline i reguły skanera |
| `docs/` | dokumentacja i dowody |

## Zasady pracy

1. Nikt nie pushuje do `main`. Zmiany wchodzą przez PR z akceptacją i zielonym CI.
2. Po sklonowaniu: `pip install pre-commit && pre-commit install`.
3. Sekrety tylko w `.env` (lokalnie), GitHub Secrets i AWS Secrets Manager.
4. Bez inline JS i CSS w szablonach, tylko pliki w `static/`.
5. Bez `|safe`, `mark_safe` i surowego SQL.

## Znane ograniczenia

- MFA jest opcjonalne, brak kodów zapasowych, klucz TOTP nie jest szyfrowany w bazie.
- Komunikat o błędnym kodzie MFA ujawnia, że hasło było poprawne.
- Brak resetu hasła przez e-mail.
- Brak listy aktywnych sesji.
- Nowe widoki wymagają ręcznego dodania kontroli dostępu (brak globalnej domyślnej odmowy).

## Prezentacja

Wspólna prezentacja zespołu (udostępniona na Teams, poza repozytorium)
pokazuje spełnione wymagania w kolejności z checklisty:

| Część | Zawartość |
|---|---|
| Wstęp | czym jest aplikacja, droga żądania, działanie w praktyce |
| Próg 3,0 | W-01 – W-13 |
| Próg 3,5 | W-14 – W-21 |
| Próg 4,0 | W-22 – W-32 |
| Próg 4,5 | R-01 – R-07, R-09, R-11, R-12 |
| Podsumowanie | testy, ograniczenia i elementy niezrobione |

Przy wymaganiach są fragmenty kodu oraz dowody: zrzuty, wyniki skanów lub opis działania.
Prezentacja powstała z pomocą AI, szczegóły w [Użycie AI](docs/ai-usage.md).

## Dokumentacja i zespół

- [Architektura](docs/architecture.md)
- [Decyzje bezpieczeństwa](docs/security-decisions.md)
- [CI/CD](docs/cicd.md)
- [Dowody spełnienia wymagań](docs/evidence.md)
- [Podział pracy](docs/team.md)
- [Użycie AI](docs/ai-usage.md)
- [Ustawienia GitHub](docs/github-settings.md)

| Osoba | Zakres |
|---|---|
| Tomasz Fic | aplikacja i testy |
| Jan Wszelaki | infrastruktura AWS |
| Michał Styk | CI/CD, skany, dokumentacja i dowody |
