variable "aws_region" {
  description = "AWS region where project infrastructure will be created."
  type        = string
  default     = "us-east-1"
}

variable "project_name" {
  description = "Short lowercase project name used in AWS resource names."
  type        = string
  default     = "project3-coincap-rebuild"

  validation {
    condition     = can(regex("^[a-z0-9][a-z0-9-]{1,28}[a-z0-9]$", var.project_name))
    error_message = "project_name must be 3-30 characters and contain only lowercase letters, numbers, and hyphens."
  }
}

variable "environment" {
  description = "Deployment environment name."
  type        = string
  default     = "dev"

  validation {
    condition     = can(regex("^[a-z0-9-]+$", var.environment))
    error_message = "environment must contain only lowercase letters, numbers, and hyphens."
  }
}

variable "force_destroy_data_lake" {
  description = "Allow Terraform destroy to delete non-empty S3 buckets. Keep false for safer learning."
  type        = bool
  default     = false
}

variable "monthly_budget_alert_email" {
  description = "Email address for AWS budget alerts. Leave empty to skip budget creation."
  type        = string
  default     = ""
}

variable "monthly_budget_amount_usd" {
  description = "Monthly AWS cost budget amount in USD."
  type        = string
  default     = "5"
}

variable "github_oidc_subject" {
  description = "Optional GitHub OIDC subject allowed to assume the deploy role, for example repo:owner/repo:ref:refs/heads/main."
  type        = string
  default     = ""
}

variable "github_oidc_provider_arn" {
  description = "Existing GitHub OIDC provider ARN. Leave empty to let Terraform create one when github_oidc_subject is set."
  type        = string
  default     = ""
}

variable "github_oidc_thumbprints" {
  description = "TLS certificate thumbprints for GitHub's OIDC provider."
  type        = list(string)
  default     = ["6938fd4d98bab03faadb97b34396831e3780aea1"]
}
