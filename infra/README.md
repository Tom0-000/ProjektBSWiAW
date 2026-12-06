# Infrastruktura jako kod (Terraform)

Tu trafi opis całego środowiska AWS (R-02): VPC, EC2, RDS, security groups,
a później ALB, WAF i Secrets Manager. Zasoby opisuje `docs/deploy-aws.md`.

Zasady:
- stan (`*.tfstate`) **nigdy** w repo, bo zawiera hasła. Użyjcie backendu S3 z szyfrowaniem
  albo przynajmniej trzymajcie stan lokalnie u jednej osoby,
- żadnych kluczy AWS w plikach. Lokalnie `aws configure sso` / profil, w CI OIDC.
