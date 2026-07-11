# Random number for account IDs
resource "random_integer" "rand_int" {
  min = 1000
  max = 2000
}

# Storage account
resource "azurerm_storage_account" "travel_advisor_account" {
  name                     = "traveladvisor${random_integer.rand_int.result}"
  account_replication_type = var.account_replication_type
  account_tier             = var.account_tier
  location                 = var.location
  resource_group_name      = var.resource_group_name

  # Restrict public access
  public_network_access_enabled = false
  allow_nested_items_to_be_public = false

  # Wait for resource group
  depends_on = [
    azurerm_resource_group.travel_advisor_rg
  ]
}

# Storage queue for passing between collectors and webapp
resource "azurerm_storage_queue" "travel_advisor_queue" {
  name = "travelqueue${random_integer.rand_int.result}"
  storage_account_id = azurerm_storage_account.travel_advisor_account.id

  # Wait for account
  depends_on = [
    azurerm_storage_account.travel_advisor_account
  ]
}