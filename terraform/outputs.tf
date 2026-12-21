output "service_specs" {
  description = "Applied local metadata; replica values do not scale real workloads."
  value       = { for name, record in terraform_data.service : name => record.output }
}

output "service_ids" {
  description = "State-backed resource IDs used to observe update versus replacement."
  value       = { for name, record in terraform_data.service : name => record.id }
}
