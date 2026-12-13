# Łańcuch: internet -> ALB (80/443) -> EC2 (8000, tylko z ALB) -> RDS (5432, tylko z EC2).
# [W-31] Żadnego portu 22 — administracja przez SSM Session Manager.

resource "aws_security_group" "alb" {
  name        = "${var.project}-alb"
  description = "Load balancer: HTTP i HTTPS z internetu"
  vpc_id      = aws_vpc.main.id

  ingress {
    description = "HTTP (tylko przekierowanie na HTTPS)"
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    description = "HTTPS"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    description = "Do aplikacji w VPC"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = [aws_vpc.main.cidr_block]
  }

  tags = { Name = "${var.project}-alb" }
}

resource "aws_security_group" "app" {
  name        = "${var.project}-app"
  description = "Aplikacja: ruch tylko z ALB"
  vpc_id      = aws_vpc.main.id

  ingress {
    description     = "gunicorn tylko z ALB"
    from_port       = 8000
    to_port         = 8000
    protocol        = "tcp"
    security_groups = [aws_security_group.alb.id]
  }

  egress {
    description = "Wyjscie: aktualizacje, obrazy Docker, SSM, RDS"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = { Name = "${var.project}-app" }
}

resource "aws_security_group" "db" {
  name        = "${var.project}-db"
  description = "Baza: PostgreSQL tylko z aplikacji"
  vpc_id      = aws_vpc.main.id

  ingress {
    description     = "PostgreSQL tylko z EC2 aplikacji"
    from_port       = 5432
    to_port         = 5432
    protocol        = "tcp"
    security_groups = [aws_security_group.app.id]
  }

  tags = { Name = "${var.project}-db" }
}
