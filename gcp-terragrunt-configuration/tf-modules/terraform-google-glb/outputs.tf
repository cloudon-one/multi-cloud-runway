output "backend-service" {
  description = "name of backend service that NEGs should attach to"
  value       = try(module.gce-lb-http.backend_services["ingress"].name, one(values(module.gce-lb-http.backend_services)).name, null)
  sensitive   = true
}

output "static-ip" {
  description = "static ip address"
  value       = module.gce-lb-http.external_ip
}

