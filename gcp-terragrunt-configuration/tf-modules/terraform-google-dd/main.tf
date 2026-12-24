locals {
  project_id = var.project_id != "" ? var.project_id : null
  project_roles = [
    "roles/browser",
    "roles/cloudasset.viewer",
    "roles/compute.viewer",
    "roles/monitoring.viewer",
  ]
  project_services = [
    "iamcredentials.googleapis.com",
    "cloudasset.googleapis.com",
    "cloudbilling.googleapis.com",
    "compute.googleapis.com",
    "monitoring.googleapis.com",
  ]
}

module "service_account" {
  source  = "nephosolutions/iam-service-account/google"
  version = "3.1.1"

  display_name = "Datadog integration"
  project_id   = local.project_id
}

resource "google_project_service" "required" {
  for_each = toset(local.project_services)

  disable_on_destroy = false
  project            = local.project_id
  service            = each.key
}

resource "google_project_iam_member" "service_account" {
  for_each = toset(local.project_roles)

  project = local.project_id
  role    = each.value
  member  = "serviceAccount:${module.service_account.email}"
}

resource "datadog_integration_gcp_sts" "project" {
  client_email = module.service_account.email
  host_filters = var.host_filters
  depends_on   = [google_project_service.required, google_project_iam_member.service_account]
}

resource "google_service_account_iam_member" "datadog_delegate" {
  service_account_id = "projects/${local.project_id}/serviceAccounts/${module.service_account.email}"
  role               = "roles/iam.serviceAccountTokenCreator"
  member             = "serviceAccount:${datadog_integration_gcp_sts.project.delegate_account_email}"
}
