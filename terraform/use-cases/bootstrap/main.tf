terraform {
  required_version = ">= 1.9.0, < 2.0.0"
}

variable "site_title" {
  description = "Nonsecret page title rendered into the first-boot recipe."
  type        = string
  default     = "DevOps training"
  nullable    = false

  validation {
    condition     = can(regex("^[A-Za-z0-9 ._-]{1,60}$", var.site_title))
    error_message = "Site title must use 1-60 letters, digits, spaces, dots, underscores or hyphens."
  }
}

locals {
  cloud_config = "#cloud-config\n${yamlencode({
    package_update = true
    packages       = ["nginx"]
    write_files = [{
      path        = "/var/www/html/index.html"
      owner       = "root:root"
      permissions = "0644"
      defer       = true
      content     = "<!doctype html><html><body><h1>${var.site_title}</h1></body></html>\n"
    }]
    runcmd = [
      ["nginx", "-t"],
      ["systemctl", "enable", "--now", "nginx"],
    ]
  })}"
}

# Local state only. A cloud provider would pass this string as VM user data.
resource "terraform_data" "bootstrap" {
  input = {
    cloud_config = local.cloud_config
  }
}

output "cloud_config" {
  description = "A rendered recipe, not evidence that a guest has executed it."
  value       = terraform_data.bootstrap.output.cloud_config
}

output "recipe" {
  description = "Terraform-decoded YAML for local structural contract checks."
  value       = yamldecode(terraform_data.bootstrap.output.cloud_config)
}

output "record_id" {
  value = terraform_data.bootstrap.id
}
