# [R-09] Konfiguracja aplikacji z hasłami (SECRET_KEY, hasła kont app i migrator) w AWS Secrets Manager.
# Serwer pobiera ją przy każdym wdrożeniu przez swoją rolę IAM (tożsamość zarządzana, bez kluczy)
# i trzyma wyłącznie w pamięci RAM (/run, tmpfs) — patrz deploy/render_env.sh.
# Wartość sekretu NIE jest w Terraformie ani w jego stanie: wgrywa ją jednorazowo
# deploy/migrate_env_to_secrets.sh na serwerze.

resource "aws_secretsmanager_secret" "app_env" {
  name        = "${var.project}/app-env"
  description = "Konfiguracja Django z hasłami (R-09)"

  # Projekt na zaliczenie: natychmiastowe usunięcie przy terraform destroy.
  recovery_window_in_days = 0
}

data "aws_iam_policy_document" "app_env" {
  statement {
    sid       = "ReadAppConfig"
    actions   = ["secretsmanager:GetSecretValue", "secretsmanager:DescribeSecret"]
    resources = [aws_secretsmanager_secret.app_env.arn]
  }
  # Potrzebne tylko raz (migrate_env_to_secrets.sh). Można usunąć po przeniesieniu haseł.
  statement {
    sid       = "WriteAppConfigOnce"
    actions   = ["secretsmanager:PutSecretValue"]
    resources = [aws_secretsmanager_secret.app_env.arn]
  }
}

resource "aws_iam_role_policy" "app_env" {
  name   = "app-env-secret"
  role   = aws_iam_role.app.id
  policy = data.aws_iam_policy_document.app_env.json
}
