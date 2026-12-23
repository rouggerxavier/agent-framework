---
{
  "category": "infra",
  "keywords": [
    "deploy",
    "release",
    "ci\\b",
    "migration",
    "migrac",
    "env\\b",
    "config",
    "dependencia",
    "logs?\\b",
    "performance",
    "docker",
    "supabase",
    "postgres",
    "rls\\b"
  ],
  "required": []
}
---

# Infraestrutura e operacao

Instrucao: escolha pela parte da infra tocada. Perfil de CI e eixo separado do
modo (ver "Saida obrigatoria"). Nao crie infra nova para necessidade futura.

| Parte | Situacao | Skill | Apoio |
|---|---|---|---|
| Dados | Auditar migration/dados | data-migration-auditor | templates/data-migration-report, rubrics/data-migration |
| Dados | Qualquer tarefa em Supabase (Auth, RLS, Edge Functions, Storage, CLI) | supabase | supabase-postgres-best-practices, authn-authz-auditor |
| Dados | Escrever ou otimizar SQL, schema, indice, policy ou funcao em Postgres | supabase-postgres-best-practices | data-migration-auditor |
| Config | Auditar configs/env | config-surface-auditor | templates/config-surface-report, docs-sync-auditor |
| Config | Auditar env/gitignore/secrets | env-gitignore-auditor | templates/env-gitignore-report, config-surface-auditor |
| Dependencias | Auditar dependencia | dependency-risk-auditor | templates/dependency-risk-report, architecture-decision |
| CI | Escolher perfil de CI e politica de espera | ci-throughput-controller | kernel/ci-throughput-policy, templates/ci-throughput-decision |
| CI | Agrupar PRs para CI de integracao | integration-batch-manager | workflows/integration-batch, kernel/ci-throughput-policy |
| Release | Release | release-verifier | workflows/release, templates/release-checklist |
| Release | Empacotar release backend | backend-release-packager | templates/backend-release-package, goal-coverage-verifier |
| Deploy de agente | Implantar e operar agente em nuvem | agent-cloud-deployer | templates/agent-cloud-deploy-spec, infra-security-auditor |
| Logs | Planejar logs de feature | feature-logging-planner | templates/feature-logging-plan, security-privacy-audit |
| Performance | Performance de React / Next.js | vercel-react-best-practices | performance-budget-auditor |
| Performance | Auditar performance budget | performance-budget-auditor | templates/performance-budget-report, rubrics/performance-budget |

Supabase: SQL em banco de producao so roda com aprovacao do usuario, mesmo que a skill sugira `execute_sql`.
`supabase`, `supabase-postgres-best-practices` e `vercel-react-best-practices` sao externas, em ingles (MIT):
`npx skills add supabase/agent-skills -g -a claude-code codex -s supabase supabase-postgres-best-practices`
`npx skills add vercel-labs/agent-skills -g -a claude-code codex -s vercel-react-best-practices`
