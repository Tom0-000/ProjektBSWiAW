# Plan prac: 10 dni

Cel: **3,0 po 3. dniu**, a potem kolejne progi. Każdy dzień kończy się działającym
`main` i zaktualizowanym [`evidence.md`](evidence.md).

Role (dopasujcie do liczby osób):
- **A, aplikacja:** Django, testy
- **B, infrastruktura:** AWS, Terraform, sieć
- **C, CI/CD i dokumentacja:** pipeline, skany, dowody, docs

Przy 2 osobach rolę C dzielicie. Przy 4 osobach czwarta osoba bierze 4,5 i pentest.

| Dzień | A: aplikacja | B: infrastruktura | C: CI/CD i dokumentacja | Kamień milowy |
|---|---|---|---|---|
| 1 | Uruchomienie szkieletu lokalnie, przegląd kodu | Konto AWS, **alarm budżetu**, domena, Terraform: VPC i podsieci | Repo publiczne, branch protection, pre-commit u wszystkich, CI zielone. **Umówić zespół do pentestu krzyżowego** | |
| 2 | Dopracowanie UI i komunikatów błędów | Terraform: EC2 (SSM zamiast SSH), RDS prywatny, security groups | `architecture.md`, `security-decisions.md` | |
| 3 | Poprawki po teście na produkcji | Deploy: Caddy + HTTPS, rekord DNS | Dowody: SSL Labs, sslscan, zrzuty, `audit_default_accounts` | **3,0** |
| 4 | W-17: strony błędów, `.git` niedostępny | W-19/W-20: osobny użytkownik bazy z minimalnymi uprawnieniami | Dowody 3,5 (securityheaders.com, test W-21 w CI) | **3,5** |
| 5 | W-29 `django-axes`, W-30 logger bezpieczeństwa z IP | W-22 ALB + ACM, W-31 SG tylko 80/443, W-23 TLS do RDS | W-26 CodeQL, W-27 Dependabot + pip-audit, W-28 secret scanning | |
| 6 | Poprawki z ZAP | W-24 deploy z GitHub Actions (OIDC → rola IAM) | W-25 wymagany review, W-32 ZAP baseline, nmap, sslscan | **4,0** |
| 7 | R-04 CSP, R-11 timeout i ponowne hasło, R-03 TOTP | R-02 domknąć Terraform, R-09 Secrets Manager + rola instancji | R-07 Trivy w CI, R-06 ZAP z bramką | |
| 8 | R-12 samoocena ASVS (V6, V7, V8) | R-01 AWS WAF z własną regułą + demo | Pentest zespołu partnerskiego (P-03) | **4,5** |
| 9 | Poprawki znalezisk (P-02) | Poprawki znalezisk | Raport z pentestu dla partnera | |
| 10 | Bufor | Bufor | Uzupełnienie dowodów, próba prezentacji | **5,0** |

## Ryzyka

- **AWS Academy / Learner Lab:** jeśli korzystacie z konta uczelnianego, IAM jest
  ograniczony. Nie zrobicie OIDC (W-24) ani własnych ról (R-09), trzeba użyć `LabRole`.
  Sprawdźcie to pierwszego dnia.
- **Koszty:** ALB i RDS kosztują także w nocy. Ustawcie AWS Budgets z alertem
  i po obronie wykonajcie `terraform destroy`.
- **Pentest krzyżowy** zależy od innego zespołu, więc trzeba go umówić 1. dnia.
