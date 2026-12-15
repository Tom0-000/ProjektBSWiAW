# [W-24] GitHub Actions -> AWS bez kluczy dostępowych (OIDC).
# Autor: osoba C (CI/CD). Do włączenia w Terraform osoby B: wymaga providera "aws"
# i ID instancji EC2: podpięte bezpośrednio jako aws_instance.app.id z compute.tf.
#
# Rola może zrobić TYLKO jedno: wysłać polecenie SSM "AWS-RunShellScript" do instancji
# aplikacji i odczytać jego wynik. Ufa wyłącznie workflowom z naszego repo uruchomionym
# w środowisku GitHub "production" (a to środowisko jest ograniczone do gałęzi main).
#
# Nie działa w AWS Academy / Learner Lab (brak uprawnień do IAM) - wtedy patrz docs/cicd.md.

variable "github_repo" {
  description = "Repozytorium w formacie owner/nazwa (informacyjnie; warunek zaufania używa github_repo_with_ids)"
  type        = string
}

variable "github_repo_with_ids" {
  description = "Repo z ID, tak jak GitHub podaje je w tokenie OIDC (pole userName w CloudTrail), np. Tom0-000@365646970/ProjektBSWiAW@1485990309"
  type        = string
}

data "aws_caller_identity" "current" {}
data "aws_region" "current" {}

resource "aws_iam_openid_connect_provider" "github" {
  url             = "https://token.actions.githubusercontent.com"
  client_id_list  = ["sts.amazonaws.com"]
  thumbprint_list = ["6938fd4d98bab03faadb97b34396831e3780aea1"]
}

data "aws_iam_policy_document" "github_trust" {
  statement {
    actions = ["sts:AssumeRoleWithWebIdentity"]
    principals {
      type        = "Federated"
      identifiers = [aws_iam_openid_connect_provider.github.arn]
    }
    condition {
      test     = "StringEquals"
      variable = "token.actions.githubusercontent.com:aud"
      values   = ["sts.amazonaws.com"]
    }
    # Tylko joby z environment: production w naszym repo (nie PR-y, nie forki).
    # GitHub wysyła w "sub" nazwy RAZEM z niezmiennymi ID właściciela i repo
    # (repo:Wlasciciel@ID/Repo@ID:...). Dzięki ID rola nie zaufa repo o tej samej nazwie,
    # gdyby ktoś je kiedyś usunął i założył od nowa (ktoś obcy pod tą samą nazwą).
    condition {
      test     = "StringEquals"
      variable = "token.actions.githubusercontent.com:sub"
      values   = ["repo:${var.github_repo_with_ids}:environment:production"]
    }
  }
}

resource "aws_iam_role" "github_deploy" {
  name                 = "github-actions-deploy"
  assume_role_policy   = data.aws_iam_policy_document.github_trust.json
  max_session_duration = 3600
}

data "aws_iam_policy_document" "github_deploy" {
  statement {
    sid     = "SendDeployCommandToAppInstanceOnly"
    actions = ["ssm:SendCommand"]
    resources = [
      "arn:aws:ec2:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:instance/${aws_instance.app.id}",
      "arn:aws:ssm:${data.aws_region.current.name}::document/AWS-RunShellScript",
    ]
  }
  statement {
    sid       = "ReadCommandResult"
    actions   = ["ssm:GetCommandInvocation", "ssm:ListCommandInvocations"]
    resources = ["*"]
  }
}

resource "aws_iam_role_policy" "github_deploy" {
  name   = "deploy-via-ssm"
  role   = aws_iam_role.github_deploy.id
  policy = data.aws_iam_policy_document.github_deploy.json
}

output "github_deploy_role_arn" {
  description = "Wklej do GitHub: Settings -> Environments -> production -> secret AWS_DEPLOY_ROLE_ARN"
  value       = aws_iam_role.github_deploy.arn
}
