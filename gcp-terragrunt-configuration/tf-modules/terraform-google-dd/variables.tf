variable "host_filters" {
  default     = []
  description = "List of key:value pairs for host tags / labels to filter Datadog montoring"
  type        = list(string)
}

variable "project_id" {
  description = "The ID of the GCP project that the service account will be created in."
  type        = string
}
