# Architektura

## Etap 3,0–3,5

```mermaid
flowchart LR
    U[Użytkownik] -- HTTPS 443 / HTTP 80 → 308 --> C
    subgraph AWS["AWS VPC"]
      subgraph PUB["Podsieć publiczna"]
        subgraph EC2["EC2 (Docker)"]
          C[Caddy<br/>TLS Let's Encrypt] --> A[Django + gunicorn<br/>użytkownik app]
        end
      end
      subgraph PRIV["Podsieci prywatne (2 AZ)"]
        D[(RDS PostgreSQL<br/>bez publicznego IP)]
      end
      A -- 5432, SG: tylko z EC2 --> D
    end
    Admin[Zespół] -. SSM Session Manager .-> EC2
```

Security groups:
- **sg-app:** 80 i 443 z `0.0.0.0/0`, brak 22 (administracja przez SSM).
- **sg-db:** 5432 tylko z `sg-app`.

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
