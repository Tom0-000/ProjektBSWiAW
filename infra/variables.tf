variable "region" {
  description = "Region AWS"
  type        = string
  default     = "eu-central-1"
}

variable "project" {
  description = "Prefiks nazw zasobów"
  type        = string
  default     = "secure-forum"
}

variable "domain_name" {
  description = "Domena aplikacji, np. mojforum.click"
  type        = string
}

variable "create_hosted_zone" {
  description = "false: domena kupiona w Route 53 (strefa już istnieje). true: domena u innego rejestratora — Terraform tworzy strefę, a Ty przepisujesz NS u rejestratora."
  type        = bool
  default     = false
}

variable "instance_type" {
  description = "Typ maszyny EC2 z aplikacją"
  type        = string
  default     = "t3.small"
}

variable "db_instance_class" {
  description = "Klasa instancji RDS"
  type        = string
  default     = "db.t4g.micro"
}

variable "alert_email" {
  description = "E-mail na alerty bezpieczeństwa (R-05) — trzeba potwierdzić subskrypcję z maila od AWS"
  type        = string
}
