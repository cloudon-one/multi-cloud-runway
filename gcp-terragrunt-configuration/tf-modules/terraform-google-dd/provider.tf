terraform {
  required_providers {
    datadog = {
      source  = "datadog/datadog"
      version = "~> 3.73"
    }
    google = {
      source  = "hashicorp/google"
      version = ">= 3.30"
    }
    random = {
      source  = "hashicorp/random"
      version = ">= 2.0"
    }
  }
  required_version = ">= 1.5.7"
}
