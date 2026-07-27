# CosmosDB account
resource "azurerm_cosmosdb_account" "travel_advisor_cosmosdb" {
  name                = "travel-advisor-cosmosdb"
  offer_type          = "Standard"
  location            = var.location
  resource_group_name = var.resource_group_name

  # Enable free tier requests
  free_tier_enabled   = true

  # Consistency policy set
  consistency_policy {
    consistency_level = "Session"
  }

  # Wait for resource group
  depends_on = [
    azurerm_resource_group.travel_advisor_rg
  ]

  # Set location
  geo_location {
    failover_priority = 0
    location          = var.location
    zone_redundant    = false
  }
}

# CosmosDB - SQL
resource "azurerm_cosmosdb_sql_database" "travel_advisor_cosmosdb" {
  name                = "travel_advisor_cosmosdb"
  resource_group_name = var.resource_group_name
  account_name        = azurerm_cosmosdb_account.travel_advisor_cosmosdb.name
}

# CosmosDB - SQL Container
resource "azurerm_cosmosdb_sql_container" "travel_advisor_container" {
  name                = "travel_advisor_container"
  resource_group_name = var.resource_group_name
  account_name        = azurerm_cosmosdb_account.travel_advisor_cosmosdb.name
  database_name       = azurerm_cosmosdb_sql_database.travel_advisor_cosmosdb.name
  partition_key_paths = ["/month"]
}