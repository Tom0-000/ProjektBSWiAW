# Podział pracy

| Osoba | Rola | Odpowiada za wymagania |
|---|---|---|
| A: _imię i nazwisko_ | Aplikacja (Django, testy, funkcje bezpieczeństwa w kodzie) | W-01…W-10, W-14…W-18, W-29, W-30, R-03, R-04, R-11, R-12 |
| B: _imię i nazwisko_ | Infrastruktura AWS (Terraform, sieć, EC2, RDS, ALB, WAF) | W-11, W-19, W-20, W-22, W-23, W-31, R-01, R-02, R-05, R-09 |
| C: _imię i nazwisko_ | CI/CD, skany, dokumentacja i dowody | W-12, W-13, W-21, W-24…W-28, W-32, R-06, R-07, R-08, organizacja pentestu krzyżowego (P-01, P-03) |

Wspólnie: pentest zespołu partnerskiego (P-03) i odpowiedź na znaleziska (P-02).

## Co konkretnie zrobiła osoba C

- Pipeline [`ci.yml`](../.github/workflows/ci.yml): testy, pip-audit, gitleaks, Trivy + kontrola
  non-root, ZAP baseline z bramką.
- [`codeql.yml`](../.github/workflows/codeql.yml): SAST dla Pythona i samych workflowów.
- [`deploy.yml`](../.github/workflows/deploy.yml) i [`infra/github-oidc.tf`](../infra/github-oidc.tf):
  wdrożenie po merge przez OIDC i SSM, smoke test.
- [`scans.yml`](../.github/workflows/scans.yml): nmap, sslscan, ZAP na produkcji.
- Ustawienia repo ([`github-settings.md`](github-settings.md)): branch protection, secret
  scanning, Dependabot, environment `production`.
- Dokumentacja: [`cicd.md`](cicd.md), [`evidence.md`](evidence.md), ten plik, [`ai-usage.md`](ai-usage.md),
  [`pentest/`](pentest/).

Wkład każdej osoby widać w historii PR-ów (*Insights → Contributors*).
