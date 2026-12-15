# [R-05] Centralne logi poza serwerem aplikacji + alarm na serię nieudanych logowań.
#
# Docker wysyła logi kontenera (w tym logger "security" z W-30) do CloudWatch Logs
# (sterownik awslogs w docker-compose.prod.yml). Z wpisów "login_failed" powstaje metryka,
# a alarm wysyła e-mail, gdy w 5 minut jest co najmniej 5 nieudanych logowań.
# Po pierwszym apply przyjdzie mail od AWS Notifications: kliknij "Confirm subscription".

resource "aws_cloudwatch_log_group" "app" {
  name              = "/${var.project}/app"
  retention_in_days = 30
}

# Rola EC2 może pisać TYLKO do tej jednej grupy logów (najmniejsze uprawnienia).
data "aws_iam_policy_document" "write_logs" {
  statement {
    actions   = ["logs:CreateLogStream", "logs:PutLogEvents", "logs:DescribeLogStreams"]
    resources = ["${aws_cloudwatch_log_group.app.arn}:*"]
  }
}

resource "aws_iam_role_policy" "write_logs" {
  name   = "write-app-logs"
  role   = aws_iam_role.app.id
  policy = data.aws_iam_policy_document.write_logs.json
}

resource "aws_cloudwatch_log_metric_filter" "login_failed" {
  name           = "login-failed"
  log_group_name = aws_cloudwatch_log_group.app.name
  pattern        = "\"login_failed\""

  metric_transformation {
    name          = "LoginFailed"
    namespace     = "SecureForum"
    value         = "1"
    default_value = "0"
  }
}

resource "aws_cloudwatch_log_metric_filter" "account_locked" {
  name           = "account-locked"
  log_group_name = aws_cloudwatch_log_group.app.name
  pattern        = "\"account_locked\""

  metric_transformation {
    name          = "AccountLocked"
    namespace     = "SecureForum"
    value         = "1"
    default_value = "0"
  }
}

resource "aws_sns_topic" "alerts" {
  name = "${var.project}-security-alerts"
}

resource "aws_sns_topic_subscription" "email" {
  topic_arn = aws_sns_topic.alerts.arn
  protocol  = "email"
  endpoint  = var.alert_email
}

resource "aws_cloudwatch_metric_alarm" "login_failed" {
  alarm_name          = "${var.project}-many-failed-logins"
  alarm_description   = "R-05: co najmniej 5 nieudanych logowań w 5 minut (możliwy atak brute force)"
  namespace           = "SecureForum"
  metric_name         = "LoginFailed"
  statistic           = "Sum"
  period              = 300
  evaluation_periods  = 1
  threshold           = 5
  comparison_operator = "GreaterThanOrEqualToThreshold"
  treat_missing_data  = "notBreaching"
  alarm_actions       = [aws_sns_topic.alerts.arn]
  ok_actions          = [aws_sns_topic.alerts.arn]
}
