# Secure Forum

Prosta aplikacja społecznościowa (posty i komentarze). Powstaje na zaliczenie
przedmiotu i ma spełniać checklistę bezpieczeństwa (OWASP ASVS 5.0, OWASP CI/CD Top 10,
CIS AWS).

- **Stack:** Python 3.13, Django 5.2 LTS, PostgreSQL (Amazon RDS), gunicorn, Docker
- **Chmura:** AWS (WAF, ALB, EC2, RDS, Secrets Manager, CloudWatch), infrastruktura w Terraformie ([`infra/`](infra/))
- **Adres:** https://forumprojekt2026.com
- **Dokumentacja:** [`docs/`](docs/), czyli [architektura](docs/architecture.md),
  [decyzje bezpieczeństwa](docs/security-decisions.md), [CI/CD](docs/cicd.md),
  [dowody](docs/evidence.md), [plan prac](docs/plan.md), [podział pracy](docs/team.md),
  [użycie AI](docs/ai-usage.md), [ustawienia GitHub](docs/github-settings.md),
  [pentest](docs/pentest/README.md)

## Uruchomienie lokalne

```bash
cp .env.example .env          # uzupełnij DJANGO_SECRET_KEY i POSTGRES_PASSWORD
docker compose up --build     # http://localhost:8000
```

Bez Dockera (SQLite):

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
DJANGO_DEBUG=True python manage.py migrate
DJANGO_DEBUG=True python manage.py runserver
```

## Testy

```bash
pytest
```

Testy w [`tests/`](tests/) mają w nazwach ID wymagań (np. `test_W07_...`).
Każdy z nich jest dowodem na zaliczenie i uruchamia się w CI przy każdym PR.

## Zasady pracy w repozytorium

1. Nikt nie pushuje do `main`. Zmiany wchodzą tylko przez PR z review i zielonym CI.
2. Każda osoba po sklonowaniu repo uruchamia
   `pip install pre-commit && pre-commit install`. Gitleaks zablokuje commit z sekretem.
3. Sekrety trzymamy wyłącznie w `.env` (lokalnie), w GitHub Secrets (CI) i w AWS
   Secrets Manager lub SSM (produkcja).
4. Do szablonów nie wstawiamy inline JS ani CSS, tylko pliki w `static/`.
5. Nie używamy `|safe`, `mark_safe` ani surowego SQL.

## Wdrożenie

Pierwsze ręczne wdrożenie: [`docs/deploy-aws.md`](docs/deploy-aws.md).
Kolejne idą automatycznie po merge do `main` ([`docs/cicd.md`](docs/cicd.md)).
