$ErrorActionPreference = "Stop"

$requiredPaths = @(
  "README.md",
  "package.json",
  "pnpm-workspace.yaml",
  "turbo.json",
  "tsconfig.base.json",
  ".env.example",
  "infra/compose/docker-compose.local.yml",
  "docs/architecture/social-agent-platform-pattern.md",
  "contracts/openapi/getmybee-api.yaml",
  "contracts/asyncapi/social-events.yaml",
  "db/postgres/migrations/000001_init_social_agent_platform.sql",
  "apps/web/src/index.ts",
  "apps/admin/src/index.ts",
  "packages/contracts/src/index.ts",
  "packages/config/src/index.ts",
  "packages/database/src/index.ts",
  "packages/observability/src/index.ts",
  "services/api-gateway/src/index.ts",
  "services/agent-orchestrator/src/index.ts",
  "services/memory-service/src/index.ts"
)

$missing = @()
foreach ($path in $requiredPaths) {
  if (-not (Test-Path -LiteralPath $path)) {
    $missing += $path
  }
}

if ($missing.Count -gt 0) {
  Write-Error ("Missing scaffold paths:`n" + ($missing -join "`n"))
}

Write-Host "Scaffold check passed: $($requiredPaths.Count) required paths exist."
