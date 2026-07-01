# Terraform Infrastructure

This folder describes the first realistic cloud infrastructure for the CoinCap rebuild.

It creates:

- An S3 data lake bucket for `raw/`, `processed/`, `analytics/`, and `reports/` data zones
- S3 public access blocking, versioning, encryption, and lifecycle rules
- An ECR repository for a future Airflow or pipeline Docker image
- An optional AWS Budget alert
- An optional GitHub Actions OIDC role for future CD

## Mental Model

Terraform works in this loop:

```text
write .tf files -> terraform init -> terraform plan -> terraform apply -> terraform state
```

The `.tf` files are the desired infrastructure. Terraform state remembers what Terraform created in AWS.

## First Run

Copy the example variables file:

```bash
cp terraform.tfvars.example terraform.tfvars
```

Edit `terraform.tfvars` for your AWS account and GitHub repo.

Then run:

```bash
terraform init
terraform fmt
terraform validate
terraform plan
```

Only run this when the plan looks safe:

```bash
terraform apply
```

To remove the resources later:

```bash
terraform destroy
```

## Important

This is real AWS infrastructure. It is intentionally cheaper and safer than starting with EC2, but it can still create cloud resources and small costs after `terraform apply`.

The GitHub OIDC role is disabled by default. Enable it later by setting `github_oidc_subject` in `terraform.tfvars`.
