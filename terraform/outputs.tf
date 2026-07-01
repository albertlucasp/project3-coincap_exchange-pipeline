output "data_lake_bucket_name" {
  description = "S3 bucket used as the project data lake."
  value       = aws_s3_bucket.data_lake.bucket
}

output "data_lake_prefixes" {
  description = "Logical data zones created inside the data lake bucket."
  value       = local.data_prefixes
}

output "airflow_ecr_repository_url" {
  description = "ECR repository URL for the Airflow/pipeline image."
  value       = aws_ecr_repository.airflow.repository_url
}

output "github_actions_role_arn" {
  description = "IAM role ARN for GitHub Actions OIDC. Empty until github_oidc_subject is set."
  value       = local.enable_github_oidc ? aws_iam_role.github_actions[0].arn : ""
}

output "monthly_budget_name" {
  description = "AWS budget name. Empty when monthly_budget_alert_email is not set."
  value       = var.monthly_budget_alert_email == "" ? "" : aws_budgets_budget.monthly_cost[0].name
}
