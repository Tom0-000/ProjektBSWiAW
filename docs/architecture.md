# Architektura

Środowisko produkcyjne w AWS (region `eu-central-1`, Frankfurt), opisane w całości w Terraformie w [`infra/`](../infra/) (R-02).
Aplikacja: https://forumprojekt2026.com

```mermaid
flowchart LR
    U[Użytkownik] -- "DNS" --> R53[Route 53]
    U -- "HTTPS 443 / HTTP 80 → 301" --> WAF[AWS WAF]
    WAF --> ALB
    subgraph AWS["AWS VPC (eu-central-1)"]
      subgraph PUB["Podsieci publiczne (2 AZ)"]
        ALB[ALB<br/>certyfikat ACM]
        EC2[EC2: Docker<br/>Django + gunicorn]
      end
      subgraph PRIV["Podsieci prywatne (2 AZ)"]
        D[(RDS PostgreSQL 17<br/>bez publicznego IP)]
      end
      ALB -- "8000, SG: tylko z ALB" --> EC2
      EC2 -- "5432, TLS verify-full" --> D
    end
    EC2 -. "rola IAM" .-> SM[Secrets Manager]
    EC2 -. "logi" .-> CW[CloudWatch Logs<br/>+ alarm → e-mail]
    Admin[Zespół] -. SSM Session Manager .-> EC2
    GH[GitHub Actions] -. "OIDC → rola IAM → SSM" .-> EC2
```

## Elementy

| Element | Rola | Wymagania |
|---|---|---|
| Route 53 | domena `forumprojekt2026.com`, rekordy ALIAS na ALB, walidacja certyfikatu | W-11 |
| AWS WAF | reguły AWS (Common, SQLi) + własne: ścieżki skanerów, limit żądań do logowania | R-01 |
| ALB + ACM | TLS 1.2/1.3, przekierowanie HTTP→HTTPS, health check `/healthz` | W-11, W-22 |
| EC2 | kontener z Django (użytkownik bez roota), dostęp tylko z ALB, administracja przez SSM, IMDSv2 | W-31, R-07 |
| RDS PostgreSQL | podsieci prywatne, wymuszony TLS, konta `migrator` / `app` | W-19, W-20, W-23 |
| Secrets Manager | hasło główne RDS i konfiguracja aplikacji; serwer czyta je rolą IAM i trzyma w RAM | R-09 |
| CloudWatch Logs | logi kontenera (w tym logger `security`), metryka i alarm nieudanych logowań | R-05, W-30 |
| GitHub Actions | wdrożenie po merge przez OIDC i SSM, bez kluczy AWS w repo | W-24 |

## Security groups

- **alb:** 80 i 443 z `0.0.0.0/0`.
- **app:** 8000 tylko z `alb`, brak 22 (administracja przez SSM).
- **db:** 5432 tylko z `app`.

## Droga żądania

1. Route 53 zwraca adres load balancera.
2. WAF sprawdza żądanie; zablokowane dostaje `403` i nie dociera do aplikacji.
3. ALB kończy TLS, dodaje `X-Forwarded-For` / `X-Forwarded-Proto` i przekazuje żądanie do EC2 na port 8000.
4. Django bierze prawdziwe IP klienta z `X-Forwarded-For` (`DJANGO_TRUSTED_PROXY_COUNT=1`), obsługuje żądanie i łączy się z RDS przez TLS.
