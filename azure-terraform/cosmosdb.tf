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

# CosmosDB database - nosql mongo
resource "azurerm_cosmosdb_mongo_database" "travel_advisor_db" {
  name                = "travel-advisor-db"
  account_name        = azurerm_cosmosdb_account.travel_advisor_cosmosdb.name
  resource_group_name = var.resource_group_name

  # Wait for account creation
  depends_on = [
    azurerm_cosmosdb_account.travel_advisor_cosmosdb
  ]
}