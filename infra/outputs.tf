output "app_url" {
  value = "https://${var.domain_name}"
}

output "alb_dns_name" {
  value = aws_lb.main.dns_name
}

output "instance_id" {
  description = "Do logowania: aws ssm start-session --target <instance_id>"
  value       = aws_instance.app.id
}

output "rds_endpoint" {
  value = aws_db_instance.main.address
}

output "rds_master_secret_arn" {
  description = "Hasło konta dbadmin w Secrets Manager"
  value       = aws_db_instance.main.master_user_secret[0].secret_arn
}

output "name_servers" {
  description = "Tylko gdy create_hosted_zone = true: wpisz te NS u rejestratora domeny"
  value       = var.create_hosted_zone ? aws_route53_zone.new[0].name_servers : []
}

output "waf_web_acl_name" {
  value = aws_wafv2_web_acl.main.name
}

output "app_log_group" {
  description = "Logi aplikacji w CloudWatch (R-05)"
  value       = aws_cloudwatch_log_group.app.name
}

output "app_env_secret_name" {
  description = "Sekret z konfiguracją aplikacji (R-09)"
  value       = aws_secretsmanager_secret.app_env.name
}
