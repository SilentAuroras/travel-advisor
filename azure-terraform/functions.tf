# Service plan for cheapest
resource "azurerm_service_plan" "travel_advisor_plan" {
  name                = "travel-advisor-plan"
  os_type             = "Linux"
  sku_name            = "FC1"
  location            = var.location
  resource_group_name = var.resource_group_name

  # Wait for resource group
  depends_on = [
    azurerm_resource_group.travel_advisor_rg
  ]
}

# Function app
resource "azurerm_linux_function_app" "travel_advisor_function" {
  name                = "travel-advisor-function"
  location            = var.location
  resource_group_name = var.resource_group_name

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

  # Site config - set python version 3.11
  site_config {
    application_stack {
      python_version = "3.11"
    }
  }
}