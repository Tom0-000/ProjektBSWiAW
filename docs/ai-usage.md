# Użycie AI

| Narzędzie | Kto | Do czego | Jak weryfikowaliśmy                                                                                                                                                                                                                                                     |
|---|---|---|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Claude (Anthropic) | zespół | Wygenerowanie szkieletu repozytorium: ustawienia Django, widoki, testy bezpieczeństwa, Dockerfile, CI, plan prac | Przegląd kodu przez zespół, uruchomienie testów, sprawdzenie ustawień z dokumentacją Django i ASVS                                                                                                                                                                      |
| Claude (Anthropic) | C | Workflowy `ci.yml` (pip-audit, Trivy, ZAP), `codeql.yml`, `deploy.yml` (OIDC + SSM), `scans.yml`, rola IAM w `infra/github-oidc.tf`, szkice dokumentacji CI/CD, instrukcja ustawień GitHub, szablony pentestu | Przegląd każdej linii; sprawdzenie w dokumentacji GitHub Actions, AWS IAM/SSM i ZAP; przebieg workflowów w zakładce Actions na testowym PR; celowe zepsucie (podatna zależność, usunięty nagłówek) i sprawdzenie, że pipeline robi się czerwony                         |
| Claude (Anthropic) | A | Funkcje bezpieczeństwa aplikacji: blokada brute force (django-axes, W-29), MFA TOTP (R-03), CSP bez `unsafe-inline` (R-04), logger bezpieczeństwa z prawdziwym IP (W-30), timeout sesji i ponowne podanie hasła (R-11), testy `tests/test_hardening.py`, samoocena `docs/asvs.md` (R-12), instrukcja `docs/github-i-wdrozenie.md` | Użycie testów weryfikujących,  ręczny przegląd każdego pliku, upraszczanie kodu i wprowadzanie poprawek, samodzielne porządkowanie nazw i komentarzy, ręczne sprawdzenie wymagań w kodzie i w checkliście, sprawdzenie zachowania w przeglądarce (ciasteczka, nagłówki) |
Zasady:
- AI nie dostaje sekretów ani danych dostępowych (kluczy, haseł, plików `.env`).
- Każda osoba odpowiada za swój kod i musi umieć wyjaśnić każdą linię.
- SHA akcji i wersje narzędzi sprawdzaliśmy sami w repozytoriach źródłowych, a nie
  braliśmy „z pamięci” modelu.

Dopisujcie kolejne użycia na bieżąco.
