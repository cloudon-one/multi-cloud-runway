variable "prefix" {
  description = "Name prefix for the network peerings"
  type        = string
  default     = ""
}

variable "export_local_custom_routes" {
  description = "Export custom routes to peer network from local network"
  type        = bool
  default     = true
}

variable "export_local_subnet_routes_with_public_ip" {
  description = "Export custom routes to peer network from local network"
  type        = bool
  default     = true
}

variable "export_peer_custom_routes" {
  description = "Export custom routes to local network from peer network"
  type        = bool
  default     = true
}

variable "export_peer_subnet_routes_with_public_ip" {
  description = "Export custom routes to local network from peer network"
  type        = bool
  default     = true
}

variable "peerings" {
  description = "Map of peering configurations. Key = peering name."
  type = map(object({
    local_network = string
    peer_network  = string
  }))
  default = {}
}
