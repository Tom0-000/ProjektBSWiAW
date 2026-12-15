# Architektura

## Architektura

```mermaid
flowchart LR
    U[Użytkownik] -- "HTTPS 443 / HTTP 80 → 301" --> ALB
    subgraph AWS["AWS VPC (eu-central-1)"]
      subgraph PUB["Podsieci publiczne (2 AZ)"]
        ALB[ALB<br/>certyfikat ACM]
        EC2[EC2: Docker<br/>Django + gunicorn]
      end
      subgraph PRIV["Podsieci prywatne (2 AZ)"]
        D[(RDS PostgreSQL<br/>bez publicznego IP)]
      end
      ALB -- "8000, SG: tylko z ALB" --> EC2
      EC2 -- "5432, TLS verify-full" --> D
    end
    Admin[Zespół] -. SSM Session Manager .-> EC2
    GH[GitHub Actions] -. "OIDC → rola IAM → SSM" .-> EC2
```

Security groups:
- **alb:** 80 i 443 z `0.0.0.0/0`.
- **app:** 8000 tylko z `alb`, brak 22 (administracja przez SSM).
- **db:** 5432 tylko z `app`.

## Etap docelowy (4,0+)

```mermaid
flowchart LR
    U[Użytkownik] --> WAF[AWS WAF] --> ALB[ALB<br/>certyfikat ACM]
    subgraph VPC
      ALB -- tylko z sg-alb --> A[EC2: Django]
      A -- TLS verify-full --> D[(RDS)]
      A -.-> SM[Secrets Manager]
      A -.-> CW[CloudWatch Logs + alarm]
    end
    GH[GitHub Actions] -- OIDC → rola IAM --> A
```
