# Datadog monitoring for Google Cloud

This module uses Datadog Security Token Service (STS) integration. A dedicated
Google service account receives Browser and viewer roles in its project. Only
the delegate returned by Datadog receives Token Creator on that account.
The module enables the IAM Credentials API and creates no service account key.

Supply Datadog provider credentials through its environment variables
`DD_API_KEY` and `DD_APP_KEY`. Keep them out of Terragrunt inputs and Git.

```hcl
module "monitoring" {
  source       = "../terraform-google-dd"
  project_id   = var.project_id
  host_filters = ["env:production"]
}
```

The outputs are `service_account_email` and comma-separated `host_filters`.

## Migration

Before applying to an existing project, review the plan for removal of the
legacy integration and its key. Arrange a staged migration with the Datadog
administrator. Establish STS and verify telemetry in a test project first.
Confirm that the existing key has no other consumers before revocation.
Review historical state access and retire old credentials after cutover.
