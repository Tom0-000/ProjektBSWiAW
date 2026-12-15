# Podział pracy

| Osoba                | Rola | Odpowiada za wymagania |
|----------------------|---|---|
| A: Tomasz Fic        | Aplikacja (Django, testy, funkcje bezpieczeństwa w kodzie) | W-01…W-10, W-14…W-18, W-29, W-30, R-03, R-04, R-11, R-12 |
| B: Jan Wszelaki      | Infrastruktura AWS (Terraform, sieć, EC2, RDS, ALB, WAF) | W-11, W-19, W-20, W-22, W-23, W-31, R-01, R-02, R-05, R-09 |
| C: Michał Styk       | CI/CD, skany, dokumentacja i dowody | W-12, W-13, W-21, W-24…W-28, W-32, R-06, R-07, R-08, organizacja pentestu krzyżowego (P-01, P-03) |

## Co konkretnie zrobiła osoba A

- Aplikacja forum (W-01): rejestracja, logowanie, wylogowanie, posty i komentarze w
  [`accounts/`](../accounts/) i [`posts/`](../posts/).
- Hasła i sesje (W-02, W-04, W-05, W-14, W-15, R-11): Argon2id, polityka haseł bez wymuszania
  znaków specjalnych, ciasteczka `Secure`/`HttpOnly`/`SameSite`, sesje w bazie, timeout
  bezczynności 30 min i bezwzględny 8 h, ponowne podanie hasła przy zmianie danych konta
  ([`config/settings.py`](../config/settings.py), [`accounts/middleware.py`](../accounts/middleware.py),
  [`accounts/forms.py`](../accounts/forms.py)).
- Autoryzacja i dane wejściowe (W-06…W-10): token CSRF, operacje zmieniające dane tylko przez POST,
  sprawdzanie autora na serwerze (`get_owned_or_403`), autoescape w szablonach, ORM,
  walidacja formularzy ([`posts/views.py`](../posts/views.py), [`posts/forms.py`](../posts/forms.py)).
- Brak domyślnych kont (W-03): aplikacja bez panelu administratora i polecenie
  [`audit_default_accounts`](../accounts/management/commands/audit_default_accounts.py).
- Wycieki i nagłówki (W-16, W-17, W-18): HSTS, `X-Content-Type-Options`, `X-Frame-Options`,
  `Referrer-Policy`, wyłączony debug, własne strony błędów [`403/404/500`](../templates/).
- Blokada brute force (W-29): `django-axes`, 5 prób na parę IP + login, blokada 15 min,
  strona [`locked.html`](../templates/registration/locked.html).
- Logi bezpieczeństwa (W-30): [`signals.py`](../accounts/signals.py) i
  [`middleware.py`](../accounts/middleware.py), czyli logowania, odmowy dostępu, blokady,
  zmiany MFA i hasła, z prawdziwym IP z zaufanego proxy.
- MFA TOTP (R-03): włączanie z kodem QR, wymagany kod przy logowaniu, błędny kod liczy się do blokady.
- Content-Security-Policy bez `unsafe-inline` (R-04).

## Co konkretnie zrobiła osoba B

- Infrastruktura AWS w Terraformie (R-02) w [`infra/`](../infra/): VPC z podsieciami publicznymi
  i prywatnymi, security groups, RDS, EC2, ALB, certyfikat ACM i rekordy Route 53; domena
  `forumprojekt2026.com`.
- HTTPS i load balancer (W-11, W-22): ALB z TLS 1.2/1.3, przekierowanie HTTP→HTTPS,
  health check `/healthz` ([`config/middleware.py`](../config/middleware.py)).
- Baza (W-19, W-20, W-23): RDS bez publicznego IP, wymuszony TLS z weryfikacją certyfikatu,
  konta `migrator` i `app` z minimalnymi uprawnieniami ([`deploy/init_server.sh`](../deploy/init_server.sh)).
- Hardening sieci (W-31): z internetu tylko 80/443 na ALB, bez SSH (SSM Session Manager), IMDSv2.
- Wdrożenie na serwer: [`deploy/`](../deploy/), integracja roli OIDC osoby C z instancją
  i naprawa warunku zaufania (format `sub` z ID repozytorium, diagnoza przez CloudTrail).
- WAF z własnymi regułami (R-01, [`infra/waf.tf`](../infra/waf.tf)).
- Logi w CloudWatch i alarm na serię nieudanych logowań (R-05, [`infra/logging.tf`](../infra/logging.tf)).
- Hasła w AWS Secrets Manager, na serwerze tylko w RAM (R-09, [`infra/secrets.tf`](../infra/secrets.tf),
  [`deploy/render_env.sh`](../deploy/render_env.sh)).
- Dokumentacja: [`architecture.md`](architecture.md), [`deploy-aws.md`](deploy-aws.md),
  [`infra/README.md`](../infra/README.md), część infrastrukturalna [`security-decisions.md`](security-decisions.md).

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
