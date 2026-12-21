locals {
  name_prefix = "${var.environment}-lab"
}

# Built into Terraform: stores data in state, with no external provider/account.
resource "terraform_data" "service" {
  for_each = var.services

  input = {
    name     = "${local.name_prefix}-${each.key}"
    port     = each.value.port
    replicas = each.value.replicas
  }
}
