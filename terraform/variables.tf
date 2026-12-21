variable "environment" {
  description = "Environment label stored in the local service specification."
  type        = string
  default     = "dev"
  nullable    = false

  validation {
    condition     = contains(["dev", "staging", "prod"], var.environment)
    error_message = "Environment must be dev, staging, or prod."
  }
}

variable "services" {
  description = "Local service specifications; these values do not deploy services."
  type = map(object({
    port     = number
    replicas = number
  }))
  default = {
    api    = { port = 8080, replicas = 1 }
    worker = { port = 9090, replicas = 1 }
  }
  nullable = false

  validation {
    condition     = length(var.services) > 0 && alltrue([for name in keys(var.services) : can(regex("^[a-z][a-z0-9-]{0,31}$", name))])
    error_message = "Services must be nonempty and names must use lowercase letters, digits, or hyphens, starting with a letter (max 32 characters)."
  }

  validation {
    condition = try(alltrue([
      for service in values(var.services) :
      service.port >= 1 && service.port <= 65535 && floor(service.port) == service.port &&
      service.replicas >= 1 && service.replicas <= 5 && floor(service.replicas) == service.replicas
    ]), false)
    error_message = "Each service needs an integer port (1-65535) and integer replicas (1-5)."
  }
}
