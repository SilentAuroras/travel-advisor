# Service plan for cheapest
resource "azurerm_service_plan" "travel_advisor_plan" {
  name                = "travel-advisor-plan"
  os_type             = "Linux"
  sku_name            = "Y1"
  location            = var.location
  resource_group_name = var.resource_group_name

  # Wait for resource group
  depends_on = [
    azurerm_resource_group.travel_advisor_rg
  ]
}

# Function app - data analyzer
resource "azurerm_linux_function_app" "travel-advisor-data-analyzer" {
  name                = "travel-advisor-data-analyzer"
  location            = var.location
  resource_group_name = var.resource_group_name

  # Public access
  public_network_access_enabled = true
  
  # Service plan pull from above
  service_plan_id = azurerm_service_plan.travel_advisor_plan.id

  # Storage account and key
  storage_account_name = azurerm_storage_account.travel_advisor_account.name
  storage_account_access_key = azurerm_storage_account.travel_advisor_account.primary_access_key

  # Wait for service plan
  depends_on = [
    azurerm_service_plan.travel_advisor_plan,
    azurerm_storage_account.travel_advisor_account
  ]

  # Do not change github actions settings
  lifecycle {
    ignore_changes = [
      app_settings["WEBSITE_RUN_FROM_PACKAGE"],
      app_settings["WEBSITE_CONTENTAZUREFILECONNECTIONSTRING"],
      app_settings["WEBSITE_CONTENTSHARE"],
      app_settings["WEBSITE_ENABLE_SYNC_UPDATE_SITE"]
    ]
  }

  # Environment settings for connections
  app_settings = {

    # Build options
    "SCM_DO_BUILD_DURING_DEPLOYMENT" = "true"
    "ENABLE_ORYX_BUILD" = "true"
    "AzureWebJobsFeatureFlags" = "EnableWorkerIndexing"

    # Env variables for functions
    "AzureWebJobsStorage" = azurerm_storage_account.travel_advisor_account.primary_connection_string,
    "QUEUE_NAME" = azurerm_storage_queue.travel_advisor_queue.name,
    "DATABASE_NAME" = azurerm_cosmosdb_sql_database.travel_advisor_cosmosdb.name,
    "CONTAINER_NAME" = azurerm_cosmosdb_sql_container.travel_advisor_container.name,
    "CosmosDBConnection" = azurerm_cosmosdb_account.travel_advisor_cosmosdb.primary_sql_connection_string
  }

  # Site config - set python version 3.11
  site_config {
    application_stack {
      python_version = "3.11"
    }
  }
}

# Function app - data collector
resource "azurerm_linux_function_app" "travel-advisor-data-collector" {
  name                = "travel-advisor-data-collector"
  location            = var.location
  resource_group_name = var.resource_group_name

  # Public access
  public_network_access_enabled = true

  # Service plan pull from above
  service_plan_id = azurerm_service_plan.travel_advisor_plan.id

  # Storage account and key
  storage_account_name = azurerm_storage_account.travel_advisor_account.name
  storage_account_access_key = azurerm_storage_account.travel_advisor_account.primary_access_key

  # Wait for service plan
  depends_on = [
    azurerm_service_plan.travel_advisor_plan,
    azurerm_storage_account.travel_advisor_account
  ]

  # Do not change github actions settings
  lifecycle {
    ignore_changes = [
      app_settings["WEBSITE_RUN_FROM_PACKAGE"],
      app_settings["WEBSITE_CONTENTAZUREFILECONNECTIONSTRING"],
      app_settings["WEBSITE_CONTENTSHARE"],
      app_settings["WEBSITE_ENABLE_SYNC_UPDATE_SITE"]
    ]
  }

  # Environment settings for connections
  app_settings = {

    # Build options
    "SCM_DO_BUILD_DURING_DEPLOYMENT" = "true"
    "ENABLE_ORYX_BUILD" = "true"
    "AzureWebJobsFeatureFlags" = "EnableWorkerIndexing"

    # Env variables for functions
    "AzureWebJobsStorage" = azurerm_storage_account.travel_advisor_account.primary_connection_string,
    "QUEUE_NAME" = azurerm_storage_queue.travel_advisor_queue.name,
    "DATABASE_NAME" = azurerm_cosmosdb_sql_database.travel_advisor_cosmosdb.name,
    "CONTAINER_NAME" = azurerm_cosmosdb_sql_container.travel_advisor_container.name,
    "CosmosDBConnection" = azurerm_cosmosdb_account.travel_advisor_cosmosdb.primary_sql_connection_string
  }

  # Site config - set python version 3.11
  site_config {
    application_stack {
      python_version = "3.11"
    }
  }
}

# Function app - webapp
resource "azurerm_linux_function_app" "travel-advisor-webapp" {
  name                = "travel-advisor-webapp"
  location            = var.location
  resource_group_name = var.resource_group_name

  # Public access
  public_network_access_enabled = true

  # Service plan pull from above
  service_plan_id = azurerm_service_plan.travel_advisor_plan.id

  # Storage account and key
  storage_account_name = azurerm_storage_account.travel_advisor_account.name
  storage_account_access_key = azurerm_storage_account.travel_advisor_account.primary_access_key

  # Wait for service plan
  depends_on = [
    azurerm_service_plan.travel_advisor_plan,
    azurerm_storage_account.travel_advisor_account,
    azurerm_linux_function_app.travel-advisor-data-analyzer,
  ]

  # Do not change github actions settings
  lifecycle {
    ignore_changes = [
      app_settings["WEBSITE_RUN_FROM_PACKAGE"],
      app_settings["WEBSITE_CONTENTAZUREFILECONNECTIONSTRING"],
      app_settings["WEBSITE_CONTENTSHARE"],
      app_settings["WEBSITE_ENABLE_SYNC_UPDATE_SITE"]
    ]
  }
  
  # Environment settings for connections
  app_settings = {

    # Build options
    "ENABLE_ORYX_BUILD" = "true"
    "SCM_DO_BUILD_DURING_DEPLOYMENT" = "true"
    "AzureWebJobsFeatureFlags" = "EnableWorkerIndexing"

    # Env variables for functions
    "AzureWebJobsStorage" = azurerm_storage_account.travel_advisor_account.primary_connection_string,
    "QUEUE_NAME" = azurerm_storage_queue.travel_advisor_queue.name
    "ANALYZER_HOST" = azurerm_linux_function_app.travel-advisor-data-analyzer.default_hostname
  }

  # Site config - set python version 3.11
  site_config {
    application_stack {
      python_version = "3.11"
    }
  }
}