# Japan Travel Advisor
Learning project to provide high-level travel considerations for Japan.

## Project Overview
This repository create the following:
- `webapp/` - Azure Functions Python app for form input handling and report presentation
- `azure-terraform/` - Terraform infrastructure to provision Azure resources, including:
    - Azure Resource Group
    - Azure Storage Account + Queue
    - Azure Cosmos DB (Mongo)
    - Linux Azure Function App
- `data-collector/` - Data collector script and consumers for weather, flight cost summary, holidays, tourism, and typhoon data
- `data-analyzer/` - Data analyzer script for combining travel considerations
- `tests/` - Unit tests for all modules

Rough architecture is as follows:
![architecture](screenshots/project_architecture.png)

## Prerequisites
- Python 3.11+
- Azure CLI
- Azure Functions Core Tools
- Terraform
- Azure App Registration

## Run Unit Tests
From the repository root run:
```bash
python -m unittest
```

## Azure Deployment

### 1. Configure Terraform
Create `azure-terraform/terraform.tfvars` with the following environment values:
```hcl
location = ""
account_tier = ""
resource_group_name = ""
account_replication_type = ""
queue_name = ""
```

## 2. Deploy Azure Infrastructure

From the `azure-terraform/` directory:
```bash
terraform init
terraform plan
terraform apply
```

This creates:
- Resource group: `<resource_group_name>`
- Storage account: `traveladvisor<random>`
- Storage queue: `travelqueue<random>`
- Cosmos DB account: `travel-advisor-cosmosdb`
- Cosmos DB Mongo database: `travel-advisor-db`
- Linux Function App: `travel-advisor-function`

## 3. Functions deployed via GitHub Actions
- Add the app registration as contributor for the resource group
- Current setup deploys Azure function code via GitHub actions as defined in [deploy-functions.yml](.github/workflows/deploy-functions.yml)