# [R-01] AWS WAF przed load balancerem: reguły zarządzane AWS + dwie WŁASNE reguły.
# Koszt: ok. 9 $/mies. (Web ACL 5 $ + 1 $ za każdą regułę) + 0,60 $ za milion żądań.
#
# Demo zablokowanego ataku (403 z WAF, żądanie nie dociera do aplikacji):
#   curl -i https://<domena>/.env                       -> reguła block-scanner-paths
#   curl -i "https://<domena>/?q=1%27%20OR%20%271%27=%271"  -> AWS SQLi rule set
#   seria >20 żądań do /accounts/login/ w 5 min z 1 IP  -> reguła login-rate-limit
# Widok w konsoli: WAF & Shield -> Web ACLs (region Frankfurt) -> secure-forum-waf -> Sampled requests.
#
# /.git celowo NIE jest blokowany przez WAF: smoke test w deploy.yml oczekuje tam 404 z aplikacji (W-17).

resource "aws_wafv2_regex_pattern_set" "scanner_paths" {
  name  = "${var.project}-scanner-paths"
  scope = "REGIONAL"

  regular_expression {
    regex_string = "^/(\\.env|\\.aws|wp-admin|wp-login\\.php|xmlrpc\\.php|phpmyadmin)"
  }
}

resource "aws_wafv2_web_acl" "main" {
  name  = "${var.project}-waf"
  scope = "REGIONAL"

  default_action {
    allow {}
  }

  # --- Własna reguła 1: ścieżki, o które pytają tylko automatyczne skanery ---
  rule {
    name     = "block-scanner-paths"
    priority = 1

    action {
      block {}
    }

    statement {
      regex_pattern_set_reference_statement {
        arn = aws_wafv2_regex_pattern_set.scanner_paths.arn
        field_to_match {
          uri_path {}
        }
        text_transformation {
          priority = 0
          type     = "LOWERCASE"
        }
      }
    }

    visibility_config {
      cloudwatch_metrics_enabled = true
      metric_name                = "block-scanner-paths"
      sampled_requests_enabled   = true
    }
  }

  # --- Własna reguła 2: limit żądań do logowania z jednego IP (uzupełnia django-axes, W-29) ---
  rule {
    name     = "login-rate-limit"
    priority = 2

    action {
      block {}
    }

    statement {
      rate_based_statement {
        limit                 = 20
        evaluation_window_sec = 300
        aggregate_key_type    = "IP"

        scope_down_statement {
          byte_match_statement {
            search_string         = "/accounts/login"
            positional_constraint = "STARTS_WITH"
            field_to_match {
              uri_path {}
            }
            text_transformation {
              priority = 0
              type     = "NONE"
            }
          }
        }
      }
    }

    visibility_config {
      cloudwatch_metrics_enabled = true
      metric_name                = "login-rate-limit"
      sampled_requests_enabled   = true
    }
  }

  # --- Reguły zarządzane przez AWS ---
  rule {
    name     = "aws-common"
    priority = 10

    override_action {
      none {}
    }

    statement {
      managed_rule_group_statement {
        name        = "AWSManagedRulesCommonRuleSet"
        vendor_name = "AWS"
      }
    }

    visibility_config {
      cloudwatch_metrics_enabled = true
      metric_name                = "aws-common"
      sampled_requests_enabled   = true
    }
  }

  rule {
    name     = "aws-sqli"
    priority = 20

    override_action {
      none {}
    }

    statement {
      managed_rule_group_statement {
        name        = "AWSManagedRulesSQLiRuleSet"
        vendor_name = "AWS"
      }
    }

    visibility_config {
      cloudwatch_metrics_enabled = true
      metric_name                = "aws-sqli"
      sampled_requests_enabled   = true
    }
  }

  visibility_config {
    cloudwatch_metrics_enabled = true
    metric_name                = "${var.project}-waf"
    sampled_requests_enabled   = true
  }
}

resource "aws_wafv2_web_acl_association" "alb" {
  resource_arn = aws_lb.main.arn
  web_acl_arn  = aws_wafv2_web_acl.main.arn
}
