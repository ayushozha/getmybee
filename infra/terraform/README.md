# Terraform Scaffold

This folder is reserved for cloud infrastructure as code.

Recommended module split:

- `networking`: VPC/VNet, private subnets, NAT, DNS, WAF, cloud load balancers.
- `kubernetes`: cluster, node pools, Gateway API or Ingress controller, service accounts.
- `datastores`: managed PostgreSQL, MongoDB, Redis, vector DB, graph DB, backups.
- `observability`: OpenTelemetry collector targets, log sinks, alert policies.
- `secrets`: references to external secret manager entries, not raw secret values.

Keep app runtime manifests under `infra/kubernetes`. Keep provider-specific cloud resources here.
