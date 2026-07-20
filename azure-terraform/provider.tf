# Providers
terraform {
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "4.81.0"
    }
    random = {
      source  = "hashicorp/random"
      version = "3.8.1"
    }
  }
}

# Configure Azure provider
provider "azurerm" {
  features {}
}

# Resource group for project
resource "azurerm_resource_group" "travel_advisor_rg" {
  location = var.location
  name     = var.resource_group_name
}