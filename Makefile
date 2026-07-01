AIRFLOW_UID ?= $(shell id -u)
DOCKER ?= docker
COMPOSE_FILE ?= docker-compose.yml
DOCKER_COMPOSE ?= $(DOCKER) compose -f $(COMPOSE_FILE)

.PHONY: extract transform validate query visualize quarto-dashboard dag-check test pipeline terraform-fmt terraform-init terraform-validate terraform-plan terraform-apply terraform-destroy airflow-up airflow-down airflow-logs airflow-shell

extract:
	PYTHONPATH=src uv run python -m coincap_rebuild.extract

transform:
	PYTHONPATH=src uv run python -m coincap_rebuild.transform

validate:
	PYTHONPATH=src uv run python -m coincap_rebuild.validate

query:
	PYTHONPATH=src uv run python -m coincap_rebuild.query

visualize:
	PYTHONPATH=src uv run python -m coincap_rebuild.visualize

quarto-dashboard:
	cd visualization && quarto render dashboard.qmd

dag-check:
	python3 -m py_compile dags/coincap_pipeline.py

test:
	PYTHONPATH=src uv run --group dev pytest -q

pipeline: extract transform validate query visualize

terraform-fmt:
	terraform -chdir=terraform fmt -recursive

terraform-init:
	terraform -chdir=terraform init

terraform-validate:
	terraform -chdir=terraform validate

terraform-plan:
	terraform -chdir=terraform plan

terraform-apply:
	terraform -chdir=terraform apply

terraform-destroy:
	terraform -chdir=terraform destroy

airflow-up:
	mkdir -p logs plugins
	AIRFLOW_UID=$(AIRFLOW_UID) $(DOCKER_COMPOSE) up airflow-init
	AIRFLOW_UID=$(AIRFLOW_UID) $(DOCKER_COMPOSE) up --build -d airflow-apiserver airflow-scheduler airflow-dag-processor

airflow-down:
	AIRFLOW_UID=$(AIRFLOW_UID) $(DOCKER_COMPOSE) down --volumes --remove-orphans

airflow-logs:
	AIRFLOW_UID=$(AIRFLOW_UID) $(DOCKER_COMPOSE) logs -f airflow-apiserver airflow-scheduler airflow-dag-processor

airflow-shell:
	AIRFLOW_UID=$(AIRFLOW_UID) $(DOCKER_COMPOSE) exec airflow-apiserver bash
