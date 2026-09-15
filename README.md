# Travel Advisor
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

## Architecture
```mermaid
graph TB
    subgraph Azure["Azure"]
        subgraph Compute["Compute"]
            Webapp["Webapp<br/>(Function App)"]
            Collector["Collector<br/>(Function App)"]
            Analyzer["Analyzer<br/>(Function App)"]
        end
        subgraph Storage["Storage"]
            Queue["Queue Storage"]
            CosmosDB["Cosmos DB"]
        end
    end
    subgraph External["External APIs"]
        HolidayAPI["Holiday Data<br/>(Static List)"]
        WeatherAPI["Weather API<br/>(Open-Meteo)"]
    end
    
    User["User"]
    User -->|HTTP| Webapp
    Webapp -->|POST month| Queue
    Queue -->|Trigger| Collector
    Collector -->|Query| HolidayAPI
    Collector -->|Query| WeatherAPI
    Collector -->|Write| CosmosDB
    Webapp -->|Query| Analyzer
    Analyzer -->|Read| CosmosDB
    Analyzer -->|JSON Response| Webapp
    Webapp -->|HTML| User
```

## Sequence Diagram
```mermaid
sequenceDiagram
    participant User as User Form
    participant Queue as Queue
    participant Collector as Collector
    participant HolidayAPI as Holiday Consumer
    participant WeatherAPI as Weather Consumer
    participant CosmosDB as Cosmos DB
    participant Analyzer as Analyzer

    User->>Queue: selects month
    Queue->>Collector: message queue trigger
    Collector->>HolidayAPI: call
    HolidayAPI-->>Collector: returns string
    Collector->>WeatherAPI: call
    WeatherAPI-->>Collector: returns dict
    Collector->>CosmosDB: writes combined record
    User->>Analyzer: requests data
    Analyzer->>CosmosDB: retrieves from DB
    CosmosDB-->>Analyzer: returns dataframe
    Analyzer-->>User: returns JSON
```

## Prerequisites
- Python 3.11+
- Azure CLI
- Azure Functions Core Tools
- Terraform
- An Azure subscription
- An Azure app registration or service principal for GitHub Actions deployment

## Run Unit Tests
From the repository root run:
```bash
python3 -m unittest discover -s tests -p "test*.py"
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
database_name = ""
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

## 4. Deployed webapp
The project is deployed in Microsoft Azure using Azure functions as the base of the application, which in turn call separate azure functions for the web application, data collector, and data analyzer. These use an Azure Storage queue to pass message between the application components.

The application flows roughly as follows: the user selects a month in a form, which then adds the month selected to the Storage Queue.

![webapp](screenshots/webapp.png)

Once added to the queue, the data collector triggers on items being added to the queue, then queries the weather API to return summarized information about that month. This data includes average temperature, which is an average of the data from the openmeteo weather api.

![webapp2](screenshots/webapp2.png)

This uses the openmeteo to query and return data for the given month. Major holidays are hard coded into a separate script which returns large relevant holidays.
