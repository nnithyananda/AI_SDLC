# Technical Specification Document
## AI-Orchestrated SDLC Platform

---

## 1. Document Control

| Field | Value |
|---|---|
| Document Title | AI-Orchestrated SDLC Platform — Technical Specification Document |
| Version | 0.2 (Draft for review) |
| Status | Draft |
| Prepared For | Opteamix |
| Document Owner | Head of Platform Engineering, Opteamix |
| Primary Approver | Head of Platform Engineering |
| Co-Approvers | CTO, Principal Architects, Head of Security & Compliance |
| Distribution | Opteamix Internal — Platform Engineering, Principal Architects, DevSecOps, Security & Compliance |
| Companion Document | `AI_Orchestrated_SDLC_Platform_BRD.md` v0.3 |
| Review Cadence | Per Phase exit; whenever a Must-priority BRD requirement changes |

### Change Log
| Version | Date | Author | Change Summary |
|---|---|---|---|
| 0.1 | 2026-05-13 | Platform Engineering | Initial TSD derived from BRD v0.2 |
| 0.2 | 2026-05-13 | Platform Engineering | Added vendor-neutrality of generated applications as a core design principle (§4.2 Principle 7); specified Provider Abstraction Layer (PAL) in patterns and scaffolds; updated Architect agent contract to default to vendor-neutral; extended traceability matrix for BR-F-206..208 and BR-NF-703..705; aligned with BRD v0.3 |

---

## 2. Introduction & Scope

### 2.1 Purpose
This document specifies **how** the AI-Orchestrated SDLC Platform will be built and operated to satisfy the requirements in the BRD. It is the source of truth for Platform Engineering implementation and for downstream design reviews by Security, Architecture, and Operations.

### 2.2 Scope
- Logical and physical architecture of the platform.
- Specification of every platform component including the 11 SDLC agents and cross-cutting services.
- Data architecture, schemas, and storage decisions.
- API surfaces and integration adapter specifications.
- Infrastructure, deployment, and per-tenant isolation design.
- Security, observability, evaluation, performance, and cost design.
- Open technical decisions deferred to specific phases.

### 2.3 Out of Scope
- Detailed designs of external systems being integrated with (e.g., the Anthropic API, SonarQube internals).
- Engagement-specific application designs (those are produced by the Architect agent on a per-engagement basis).
- Client-specific deployment configurations beyond the platform's pluggable adapter model.

### 2.4 Audience
- **Primary:** Platform Engineering team building and operating the platform.
- **Secondary:** Principal Architects reviewing architectural integrity; DevSecOps reviewing security/compliance design; SRE reviewing operability.

### 2.5 Relationship to the BRD
Every Must-priority BRD requirement has a corresponding section or component in this TSD. The BRD-to-TSD traceability matrix in Appendix A confirms coverage.

---

## 3. References

| Reference | Description |
|---|---|
| BRD v0.2 | `AI_Orchestrated_SDLC_Platform_BRD.md` — companion BRD |
| Actor Model | Captured in plan file and memory (`project-opteamix-ai-sdlc`); 11 SDLC stages with AI/human responsibilities |
| Training Guide v0.1 | `AI_Orchestrated_SDLC_Platform_Training_Guide.md` — operational training |
| Anthropic Claude Agent SDK | Agent runtime documentation |
| `inspect-ai` | Eval harness framework (selected base, BR-I-113) |
| OWASP LLM Top 10 | Threat model reference for AI-specific risks |
| EU AI Act | Regulatory reference for risk classification (BR-NF-110) |

---

## 4. System Overview

### 4.1 Conceptual View

The platform is composed of three planes and a per-tenant layer:

```
┌──────────────────────────────────────────────────────────────────┐
│                      CONTROL PLANE (shared)                       │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────┐         │
│  │ Web UI / │ │ Control  │ │ Auth /   │ │ Workflow /   │         │
│  │ CLI      │ │ API      │ │ RBAC     │ │ Orchestration│         │
│  └──────────┘ └──────────┘ └──────────┘ └──────────────┘         │
└──────────────────────────────────────────────────────────────────┘
┌──────────────────────────────────────────────────────────────────┐
│                  AGENT & KNOWLEDGE PLANE (shared)                 │
│  ┌─────────────────┐  ┌─────────────────┐  ┌───────────────────┐ │
│  │ Agent Runtime   │  │ Knowledge Layer │  │ Eval Harness      │ │
│  │ (Claude Agent   │  │ (RAG / vector / │  │ (inspect-ai)      │ │
│  │  SDK + 11       │  │ prompt library /│  │                   │ │
│  │  agent defs)    │  │ patterns / scfd)│  │                   │ │
│  └─────────────────┘  └─────────────────┘  └───────────────────┘ │
└──────────────────────────────────────────────────────────────────┘
┌──────────────────────────────────────────────────────────────────┐
│                  GOVERNANCE PLANE (shared)                        │
│  ┌───────────┐ ┌────────────┐ ┌──────────┐ ┌──────────────────┐  │
│  │ Audit Log │ │ AI Risk    │ │ Kill     │ │ Approval         │  │
│  │ Store     │ │ Register   │ │ Switch   │ │ Workflows        │  │
│  │ (immut.)  │ │            │ │ Service  │ │                  │  │
│  └───────────┘ └────────────┘ └──────────┘ └──────────────────┘  │
└──────────────────────────────────────────────────────────────────┘
┌──────────────────────────────────────────────────────────────────┐
│              PER-TENANT LAYER (isolated per engagement)           │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌────────┐  │
│  │ Engmt.   │ │ Cloud    │ │ Secrets  │ │ Vector   │ │ Anthr. │  │
│  │ Repo     │ │ Account  │ │ Vault    │ │ Index    │ │ API Key│  │
│  │ (SCM)    │ │          │ │          │ │ (RAG)    │ │        │  │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘ └────────┘  │
└──────────────────────────────────────────────────────────────────┘
       │                                              │
       ▼                                              ▼
┌──────────────┐                          ┌────────────────────────┐
│ External:    │                          │ External:              │
│ Anthropic    │                          │ Client systems         │
│ API          │                          │ (CI/CD, observability) │
└──────────────┘                          └────────────────────────┘
```

### 4.2 Key Design Principles (architectural translation of BRD Operating Principles)

1. **Single-agent loop per task.** Each SDLC task is owned by one agent running a Claude Agent SDK loop with a scoped tool set. No agent-to-agent direct hand-offs at runtime; coordination happens via persisted artifacts (`spec.yaml`, ADRs, PRs).
2. **Stateless agents, stateful artifacts.** Agents are stateless; everything an agent needs is read from the engagement repo and the knowledge layer. State changes are commits to the engagement repo.
3. **Per-tenant isolation by default.** Every engagement gets its own cloud account, secrets vault, vector index, Anthropic API key, and SCM repo. Cross-tenant calls are blocked at the network and authorization layers.
4. **Standards as data.** Patterns, scaffolds, prompts, and governance policies are versioned files in a Git-managed repo, retrieved at runtime, not compiled into code.
5. **Append-only audit.** Every agent invocation writes an immutable audit record. Object Lock + hash-chain enforces tamper evidence (BR-NF-602).
6. **Procurement over reinvention.** Foundation models, agent runtime, IDE, scanners, CI/CD, IaC, and observability are commodity components. Opteamix builds the opinionated layer: patterns, scaffolds, prompts, evals, governance.
7. **Vendor-neutral generated applications (Provider Abstraction Layer).** Applications produced by the platform on client engagements depend on vendors only through abstraction interfaces shipped in the patterns library — the **Provider Abstraction Layer (PAL)**. This applies to: AI/foundation model client (most stringent — BR-F-207), cloud provider, object storage, secrets, message bus, observability emitter, database access. Concrete provider implementations are configured at scaffold time and swappable without business-logic edits. Every pattern ships PAL implementations for at least two providers per vendor-dependent capability and CI runs an alternate-provider swap-test. Vendor-specific feature use is permitted only by named exception in the ADR (BR-F-208). **Note:** this principle constrains the *generated applications*; the platform itself still uses its specific stack chosen in §6 of this TSD.

---

## 5. Logical Architecture

### 5.1 Layered Decomposition

| Layer | Responsibility | Key Components |
|---|---|---|
| **Presentation** | Human-facing UI/CLI for TMs, architects, engineers | Web UI (React); CLI (Node/Python); IDE extensions (existing — Claude Code / Cursor) |
| **API** | Control-plane API; authenticated entry point for all platform operations | REST API (FastAPI / Node Express, TBD §17); GraphQL not in v1 |
| **Workflow / Orchestration** | Coordinates engagement state transitions and human-approval gates | Workflow engine (Temporal — see §7) |
| **Agent Runtime** | Executes individual agent invocations | Claude Agent SDK; agent definitions in versioned repo |
| **Knowledge** | Patterns, scaffolds, prompt library, RAG retrieval | Git-backed pattern/scaffold/prompt repos; vector store (per tenant); embedding service |
| **Governance** | Audit log, kill switches, approval workflows, risk register | Audit log store (S3 Object Lock or equivalent); kill switch service; AI Risk Register repo |
| **Eval** | Eval execution, golden tasks, regression tracking | `inspect-ai` runner; eval results time-series store |
| **Persistence** | Long-term storage of engagement metadata, audit logs, eval results | PostgreSQL (relational); S3 (artifacts + audit); time-series DB (metrics) |
| **Integration / Adapters** | Pluggable adapters to client tooling | Per-system adapter modules with a common contract |
| **Tenant** | Per-engagement isolated resources | Tenant repo, cloud account, secrets, vector index |

### 5.2 Component Inventory

| # | Component | Plane | Owner | BRD Anchor |
|---|---|---|---|---|
| C1 | Control API | Control | Platform Eng | BR-F-1206, BR-NF-301 |
| C2 | Web UI | Control | Platform Eng | — (UX layer) |
| C3 | CLI | Control | Platform Eng | — (UX layer) |
| C4 | Auth / RBAC service | Control | Platform Eng + DevSecOps | BR-I-114 |
| C5 | Workflow Engine | Control | Platform Eng | BR-F-202, BR-F-403, BR-F-1003 (approval gates) |
| C6 | Agent Runtime | Agent | Platform Eng | BR-F-501..1103 (all agent execution) |
| C7 | Agent Definitions Repo | Agent | Principal Architects + Platform Eng | BR-F-1205 |
| C8 | Patterns Library | Knowledge | Principal Architects | BR-F-1201 |
| C9 | Scaffold Templates Repo | Knowledge | Platform Eng + Principal Architects | BR-F-1202 |
| C10 | Prompt Template Library | Knowledge | Principal Architects + Platform Eng | BR-F-1211 |
| C11 | Vector Store (per tenant) | Knowledge | Platform Eng + DevSecOps | BR-F-1212 |
| C12 | Embedding Service | Knowledge | Platform Eng | BR-F-1212 |
| C13 | Audit Log Store | Governance | DevSecOps + Platform Eng | BR-F-1206, BR-NF-602 |
| C14 | Kill Switch Service | Governance | DevSecOps | BR-F-1207 |
| C15 | AI Risk Register | Governance | Security & Compliance | BR-F-1208 |
| C16 | Approval Workflow Service | Governance | Platform Eng | BR-F-202, BR-F-403, BR-F-1003 |
| C17 | Eval Harness | Eval | Platform Eng | BR-F-1203, BR-F-1204, BR-F-1205 |
| C18 | Eval Results Store | Eval | Platform Eng | BR-F-1203 |
| C19 | Telemetry / Observability | Cross | Platform Eng + SRE | BR-NF-302, BR-F-1001 |
| C20 | Tenant Provisioning Service | Tenant | DevSecOps + Platform Eng | BR-F-1209 |
| C21 | Integration Adapters | Integration | Platform Eng | BR-I-104..119 |

---

## 6. Technology Stack & Build/Buy

### 6.1 Stack Selection

| Concern | Selection | Phase | Rationale |
|---|---|---|---|
| Foundation model | Anthropic Claude (Opus / Sonnet / Haiku) | 1 | BR-I-101; enterprise terms with ZDR |
| Agent runtime | Claude Agent SDK | 1 | BR-I-102; native tool-use loop; first-class on chosen model |
| Multi-provider failover | AWS Bedrock (Anthropic models) + secondary provider TBD | 2 | BR-I-103, BR-NF-302 |
| Backend language | Python 3.12+ (control plane + agent host); TypeScript 5+ (web UI) | 1 | Python: best AI/SDK ecosystem; TS: standard web |
| API framework | FastAPI | 1 | Async, typed, OpenAPI-first |
| Workflow engine | Temporal (self-hosted Phase 1; consider Cloud Phase 2) | 1 | Durable workflows for approvals, retries, agent orchestration |
| Database (relational) | PostgreSQL 16 | 1 | Engagement metadata, eval results, approval state |
| Object storage | S3 (AWS) or Blob (Azure) with Object Lock | 1 | Audit logs (immutable), artifacts |
| Vector store (Phase 1 default) | pgvector (Postgres extension) | 1 | Reduces infra surface for Phase 1; revisit Phase 2 |
| Vector store (Phase 2 candidates) | Pinecone, Weaviate, OpenSearch | 2 | BR-I-119; chosen based on scale needs |
| Embedding model | `voyage-code-3` for code; `text-embedding-3-large` (OpenAI) or Voyage `voyage-3` for text | 1 | High-quality, cost-effective; ZDR-equivalent terms required |
| Cache | Redis 7 | 1 | Prompt-cache hint store, rate limiting, idempotency keys |
| Message bus | NATS (lightweight) or AWS SQS | 1 | Agent invocation queueing |
| Eval harness | `inspect-ai` | 1 | BR-I-113 |
| SCM | GitHub (default); GitLab and Azure DevOps via adapter | 1 | BR-I-104 |
| CI/CD | GitHub Actions (default); Jenkins/GitLab CI/Azure DevOps Pipelines via adapter | 1 | BR-I-106 |
| IaC for platform | Terraform | 1 | Module library reused for tenant provisioning |
| IaC for engagement scaffold | Terraform (default), Bicep (Azure-mandated engagements) | 1 | BR-I-107 |
| Container runtime | Docker | 1 | Standard |
| Orchestration | Kubernetes (EKS / AKS / GKE based on host cloud) | 1 | Standard |
| SAST | Semgrep + CodeQL | 1 | BR-I-109 |
| Code quality | SonarQube | 1 | BR-I-118 |
| Dependency scan | Snyk (default); OSV-Scanner as backup | 1 | BR-I-110 |
| Secret scan | gitleaks | 1 | BR-I-111 |
| License scan | FOSSA | 1 | BR-I-112 |
| Observability | OpenTelemetry instrumentation; export to client stack via adapter; platform-internal: Datadog (or self-hosted Grafana + Tempo + Loki + Mimir) | 1 | BR-I-108 |
| SSO/IDP | Okta / Entra ID via OIDC | 1 | BR-I-114 |
| Secrets vault | HashiCorp Vault (self-hosted) | 1 | BR-I-115 |
| Notifications | Slack + Teams adapter | 1 | BR-I-117 |
| Cloud (platform control plane) | AWS (primary Phase 1); Azure deployment achievable Phase 2 | 1 | Match Opteamix existing posture |

### 6.2 Build vs Buy vs Integrate Decision Table (component-level)

| Component | Decision | Rationale |
|---|---|---|
| Foundation model | **Buy** | Commodity; specialization is in prompts and patterns |
| Agent runtime (Claude Agent SDK) | **Buy + extend** | Reimplementing the tool-use loop is wasted work |
| Web UI / CLI | **Build** | Tight to engagement workflows; not generic |
| Control API | **Build** | Workflow logic specific to Opteamix governance |
| Workflow engine | **Buy (OSS)** | Temporal is mature; do not build durable execution |
| Patterns library | **Build (content) + Buy (Git hosting)** | Content is IP; storage is commodity |
| Scaffold templates | **Build (content) + Buy (Git hosting)** | Same |
| Prompt library | **Build (content) + Buy (Git hosting)** | Same |
| Vector store | **Buy (pgvector then Pinecone/Weaviate)** | Solved problem |
| Eval harness | **Buy + extend (`inspect-ai`)** | Strong OSS base |
| Audit log store | **Buy (S3 Object Lock)** | Solved by S3; we build hash-chaining on top |
| Kill switch service | **Build (thin)** | Trivial; central control point |
| AI Risk Register | **Build (markdown in repo)** | Lightweight; content is the asset |
| SAST/SCA/secret/license/quality scanners | **Buy** | Mature market |
| Observability | **Buy + adapter** | Per-client stack varies |
| Secrets vault | **Buy (Vault)** | Standard |
| SSO | **Buy** | Standard |
| Tenant provisioning | **Build (thin)** | Wraps Terraform + cloud APIs |

---

## 7. Component Specifications

### 7.1 Control API (C1)

- **Stack:** FastAPI on Python 3.12; OpenAPI 3.1 specification published.
- **Auth:** OIDC bearer tokens via Auth service (C4); per-request RBAC check against role+tenant.
- **Endpoints (selected, full OpenAPI in repo):**
  - `POST /v1/engagements` — create engagement; provisions tenant resources via C20.
  - `GET /v1/engagements/{id}` — engagement state.
  - `POST /v1/engagements/{id}/intake` — trigger Intake Analyst run.
  - `GET /v1/engagements/{id}/spec` — fetch parsed spec.yaml.
  - `POST /v1/engagements/{id}/architecture/propose` — trigger Architect agent.
  - `POST /v1/engagements/{id}/architecture/approve` — Principal Architect approves ADR (writes to engagement repo + audit log).
  - `POST /v1/engagements/{id}/scaffold` — trigger Scaffolder.
  - `POST /v1/engagements/{id}/stories/{story_id}/plan` — Feature Planner.
  - `POST /v1/engagements/{id}/stories/{story_id}/implement` — Implementer.
  - `POST /v1/agents/{agent_id}/kill` — operate kill switch (DevSecOps only).
  - `GET /v1/audit/{filter}` — audit log query (RBAC-restricted).
  - `GET /v1/evals/{agent_id}/results` — eval results.
- **Rate limiting:** Per-tenant token bucket via Redis.
- **Idempotency:** Idempotency keys on all POST endpoints (per BR-F-1206 traceability requirement).
- **BRD anchors:** Underlies BR-F-1206 (audit), BR-F-1207 (kill switch), BR-F-202/403/1003 (approvals).

### 7.2 Auth / RBAC (C4)

- **OIDC** via Opteamix Okta / Entra ID.
- **Roles** (initial set): `cto`, `principal-architect`, `tm`, `engineer-senior`, `engineer-mid`, `engineer-junior`, `devsecops`, `qe-lead`, `platform-engineer`, `tech-writer`, `auditor`, `client-po` (read-only on owned engagement).
- **Authorization model:** Role × Tenant × Resource. Every API call resolves `(user, role, tenant, resource) → allow/deny`.
- **Privileged operations** (kill switch, agent prompt change, governance policy change) require **two-person approval** workflow via C16.
- **Session policies:** 8h max session; MFA enforced for `devsecops`, `principal-architect`, `platform-engineer`, `cto`.

### 7.3 Workflow Engine (C5)

- **Temporal** workflows model long-running engagement processes:
  - `EngagementLifecycleWorkflow` — top-level, from creation to closure.
  - `IntakeWorkflow` — runs Intake Analyst, waits for human spec sign-off.
  - `ArchitectureWorkflow` — runs Architect, waits for Principal Architect approval.
  - `FeatureDeliveryWorkflow` (one per story) — planner → implementer → tests → security → review → merge.
  - `DeploymentWorkflow` — autonomous lower-env; human gate for prod.
  - `IncidentWorkflow` — triage agent + on-call coordination.
- **Approval activities** are first-class Temporal activities that emit a "waiting for human" signal; the API exposes the pending approvals.
- **Idempotency** and **retry** policies set per activity; agent invocations are retried on transient failures with backoff and a max-attempt cap.

### 7.4 Agent Runtime (C6)

- **Process model:** Each agent invocation runs in an isolated container (Kubernetes Job) with a tenant-scoped service account and tenant-scoped Anthropic API key.
- **SDK:** Claude Agent SDK (Python).
- **Common contract for every agent:**
  - Inputs: engagement context (repo URL, story ID, classification tier), retrieval context from C8/C9/C10/C11, tool allow-list.
  - Outputs: artifacts written to engagement repo (PR, commit, ADR, spec.yaml diff); audit log entry to C13.
  - Side-effects: only through the allow-listed tools; no direct network egress beyond the Anthropic endpoint and the allow-listed integrations.
- **Tool allow-list per agent** (subset shown; full list in agent definitions repo C7):

| Agent | Tools allowed |
|---|---|
| Intake Analyst | `read_brd`, `write_spec_yaml`, `flag_ambiguity` |
| Architect | `read_spec`, `read_patterns`, `read_pal_capabilities`, `write_adr`, `score_nfr`, `flag_vendor_lockin` |
| Scaffolder | `read_adr`, `read_scaffold_template`, `create_repo`, `write_files`, `run_terraform_plan`, `run_ci` |
| Feature Planner | `read_spec`, `read_repo`, `grep`, `read_patterns`, `write_plan` |
| Implementer | `read_repo`, `grep`, `read_file`, `write_file`, `run_tests`, `run_lint`, `open_pr` |
| Test Generator | `read_spec`, `read_repo`, `write_file`, `run_tests`, `run_mutation_analysis` |
| Security Reviewer | `read_pr`, `read_scan_results`, `query_owasp_map`, `write_review_comment` |
| Code Reviewer | `read_pr`, `read_repo`, `read_patterns`, `write_review_comment` |
| Doc Writer | `read_repo`, `read_pr`, `write_file` |
| Observability Wirer | `read_repo`, `write_file`, `create_dashboard`, `create_alert` |
| Ops Triage | `read_alert`, `read_audit`, `read_repo`, `propose_action` (no write to prod) |

- **Model tier routing** per BR-F-506 and BR-F-902. Default Sonnet; Opus for Architect, Code Reviewer, Security Reviewer, and any task tagged `hard`; Haiku for Doc Writer trivial drafts.
- **Prompt caching** (Anthropic prompt cache) used for the patterns/scaffold/spec context blocks (BR-NF-501).
- **Per-invocation tagging** — every model call carries headers including `tenant_id`, `engagement_id`, `agent_id`, `agent_version`, `prompt_hash`, `model`, `model_version` (BR-F-504, BR-F-1206).

#### 7.4.1 Architect Agent — Vendor-Neutrality Contract (BR-F-206, 207, 208)

The Architect agent's system prompt embeds a fixed **vendor-neutrality checklist** that every architecture proposal must address, structurally analogous to the constraints checklist in BR-F-204:

1. For every vendor-dependent capability the application requires (AI/model provider, cloud, object storage, secrets, messaging, observability, database), state whether the candidate architecture uses the pattern's PAL or a vendor-specific implementation.
2. For any vendor-specific dependency, name the vendor, state the business justification, and propose a lock-in mitigation (an alternate-provider implementation path, or an explicit acceptance of lock-in with sunset criteria).
3. Default proposals to **multi-provider** for AI/foundation model selection. Single-provider AI proposals are permitted only with named justification (e.g., a client-mandated provider).
4. ADR output includes a `vendor-dependencies` block enumerating every external vendor the application will depend on at runtime.

The `flag_vendor_lockin` tool emits a structured warning into the ADR draft whenever a vendor-specific dependency is proposed; the warning must be resolved (accepted with justification, or replaced with a PAL-routed alternative) before the ADR can be submitted for Principal Architect approval (BR-F-202, BR-F-208).

### 7.5 Agent Definitions Repo (C7)

Versioned Git repo containing one folder per agent:

```
agents/
├── intake-analyst/
│   ├── prompt.md            # System prompt; references prompt-library templates
│   ├── tools.yaml           # Allow-listed tools
│   ├── model.yaml           # Model tier policy
│   ├── eval-config.yaml     # Eval suite config
│   └── evals/
│       ├── golden/          # Golden task fixtures
│       └── rubrics/         # Rubric files for judge-graded evals
├── architect/
└── ...
```

- **Change control:** Every PR against this repo runs the eval suite for the changed agent(s); regression policy (BR-F-1205) enforced by CI.
- **Promotion:** `main` is the live version. Versions tagged with semver. Audit log captures `agent_version` per invocation for full traceability (BR-NF-601).

### 7.6 Patterns Library (C8) — BR-F-1201

Versioned Git repo, one folder per reference architecture:

```
patterns/
├── java-springboot-microservices/
│   ├── README.md
│   ├── folder-structure.md
│   ├── api-conventions.md
│   ├── logging-standards.md
│   ├── security-standards.md
│   ├── observability-standards.md
│   ├── testing-standards.md
│   ├── error-handling-standards.md
│   ├── naming-standards.md
│   └── examples/
├── dotnet-enterprise-apis/
├── react-frontend-standards/
├── python-ai-services/
├── event-driven-architecture/
└── agentic-workflow-architecture/
```

- **Versioning:** Each pattern is independently versioned via semver tags.
- **Retrieval:** Indexed into the per-tenant vector store at engagement provisioning time.
- **Compliance check:** A CI job in engagement repos runs a static pattern-conformance check (rule set published by pattern) against the changed code; surfaces violations to the AI reviewer and is the data source for K9 Architecture Compliance KPI.

**Provider Abstraction Layer (PAL) — per pattern (BR-F-1201, BR-F-207, BR-NF-704):** Each pattern ships a `pal/` directory defining provider-neutral interfaces for every vendor-dependent capability the pattern's applications use:

```
patterns/python-ai-services/
└── pal/
    ├── llm/
    │   ├── interface.py          # ModelClient ABC: complete(), stream(), tool_call()
    │   ├── providers/
    │   │   ├── anthropic.py      # Implementation
    │   │   ├── openai.py
    │   │   ├── bedrock.py
    │   │   ├── azure_openai.py
    │   │   ├── vertex.py
    │   │   └── local_ollama.py
    │   └── config-schema.yaml    # Provider selection + credentials shape
    ├── object_storage/           # S3 / Azure Blob / GCS / MinIO
    ├── secrets/                  # Vault / AWS SM / Azure KV / GCP SM
    ├── messaging/                # SQS / Service Bus / Pub/Sub / NATS / Kafka
    ├── telemetry/                # OTel exporter to Datadog / Grafana / Splunk / Dynatrace
    └── database/                 # JDBC/SQL-portable + provider-specific managed-service adapters
```

- **Two-provider minimum:** Each PAL capability ships implementations for **at least two providers** at pattern release (BR-F-1201 acceptance).
- **LLM PAL specifics:** The `ModelClient` interface normalizes prompt/response shape across providers; tool-use semantics mapped to each provider's native function-calling API; streaming abstracted; cost and latency telemetry emitted via the Telemetry PAL.
- **Provider choice is configuration, not code:** Engagements set the active provider in `engagement.yaml`; an environment-variable overlay enables per-environment overrides (e.g., dev on local Ollama, prod on Bedrock).
- **Swap test:** Each pattern's CI matrix includes a periodic alternate-provider job that runs the pattern's contract tests against a second LLM provider configuration (BR-NF-705).
- **Vendor-specific use:** Where a vendor-specific managed service (e.g., DynamoDB streams, Cosmos DB change feed) genuinely justifies lock-in, the implementation sits in the provider-specific PAL adapter, NOT in business logic, and is gated by a recorded ADR exception (BR-F-208).

### 7.7 Scaffold Templates Repo (C9) — BR-F-1202

Versioned Git repo, one folder per scaffold archetype. Initial archetypes Phase 1:
- `java-springboot-microservice/`
- `dotnet-enterprise-api/`
- `react-frontend-spa/`
- `python-ai-service/`

Each template contains:
- Source skeleton.
- `Dockerfile` and compose/Helm artifacts.
- CI/CD pipeline (GitHub Actions default; pluggable to other CI via adapter).
- Terraform module references (or Bicep equivalents for Azure-targeted).
- SonarQube config.
- Observability bootstrap (OpenTelemetry).
- Security bootstrap (scanners wired).
- README, CONTRIBUTING, ADR folder, runbook stub.
- `template.yaml` declaring version and parameter schema.

- **Generation model:** Cookiecutter-style parameterized templating handled by the Scaffolder agent. LLM generation reserved for the genuinely variable parts (per BR-F-306).
- **Vendor-neutral instantiation (BR-F-1202, BR-NF-703..705):** Templates instantiate the patterns library's Provider Abstraction Layer (PAL) — they do **not** hard-code a specific cloud, model provider, or managed service. The Scaffolder reads provider selections from `spec.yaml` (`cloudProvider`, `aiProvider`, `databaseEngine`, etc.) and wires the corresponding PAL adapters at scaffold time. Each scaffold template ships a CI job (`pal-swap-test`) that re-runs core contract tests against an alternate provider configuration as a portability gate.

### 7.8 Prompt Template Library (C10) — BR-F-1211

Versioned Git repo of reusable prompt building blocks:

```
prompts/
├── architecture-generation/
│   ├── nfr-scoring.md
│   ├── tradeoff-analysis.md
│   └── constraints-checklist.md
├── api-generation/
├── test-generation/
├── modernization-analysis/
├── security-validation/
└── documentation-generation/
```

- **Composition model:** Agent system prompts (in C7) reference template versions explicitly with content addressing (file path + semver). The agent runtime resolves these at invocation time and includes them in the prompt; the **prompt hash** stored in the audit log captures the fully composed prompt for replay (BR-NF-603).
- **Change control:** Same as agents — PR + eval delta required before merge.

### 7.9 Vector Store & RAG (C11, C12) — BR-F-1210, BR-F-1212

- **Phase 1:** pgvector inside the per-tenant Postgres. Simplifies operations and isolation.
- **Phase 2:** Migrate to Pinecone or Weaviate if throughput / latency demands.
- **Per-tenant index** is mandatory. Cross-tenant retrieval is impossible by construction (separate Postgres schemas, separate connections per tenant, network policies).
- **Indexed content per tenant:**
  - Patterns library (shared content, but indexed per tenant for query latency).
  - Scaffold templates (shared content).
  - Engagement code (tenant-specific; re-indexed on commit via webhook).
  - Engagement docs (tenant-specific).
  - Prior ADRs and runbooks (tenant-specific).
- **Embedding:** `voyage-code-3` for code chunks; `voyage-3` for text. Embedding model selection recorded in chunk metadata (BR-F-1212).
- **Chunking:** AST-aware chunking for code (per language); semantic chunking for text. Chunk metadata: `source_path`, `commit_sha`, `language`, `lines`, `tenant_id`, `classification_tier`.
- **Retrieval contract:** Every retrieval returns chunks with full provenance (source path + commit SHA), enabling lineage queries (BR-F-1212).
- **Tier-4 data exclusion:** Pre-indexing classifier blocks T4-classified content unless explicit override.

### 7.10 Audit Log Store (C13) — BR-F-1206, BR-NF-602, BR-NF-603

- **Storage:** S3 with Object Lock in Compliance Mode (or Azure Blob with immutability policy on Azure-resident deployments).
- **Schema** (BR-D-103, single record per agent invocation):

```json
{
  "audit_id": "uuid",
  "timestamp": "ISO-8601",
  "tenant_id": "string",
  "engagement_id": "string",
  "agent_id": "string",
  "agent_version": "semver",
  "prompt_hash": "sha256",   // composed prompt
  "prompt_template_refs": ["path@semver", "..."],
  "model_id": "claude-opus-4-7",
  "model_version": "string",
  "input_hash": "sha256",     // hash of agent input
  "input_size_bytes": "int",
  "output_hash": "sha256",
  "output_size_bytes": "int",
  "tool_calls": [
    {
      "tool": "string",
      "arguments_hash": "sha256",
      "result_hash": "sha256",
      "latency_ms": "int"
    }
  ],
  "human_reviewer_id": "string|null",
  "decision": "auto-approved | human-approved | rejected | failed",
  "classification_tier": "T1|T2|T3|T4",
  "duration_ms": "int",
  "cost_usd": "float",
  "prev_hash": "sha256",      // chain to previous record (tamper evidence)
  "record_hash": "sha256"     // hash of this record
}
```

- **Tamper evidence:** Hash-chaining: each record's `prev_hash` references the prior record in the tenant's audit stream. A daily Merkle root is published to a separate write-once store for cross-check.
- **Replayability (BR-NF-603):** Input/output content stored as separate Object-Locked objects keyed by hash. Replay reconstructs the exact prompt via `prompt_template_refs` + `prompt_hash`.
- **Retention (BR-D-106):** Default 7 years per Object Lock policy; configurable per tenant.

### 7.11 Kill Switch Service (C14) — BR-F-1207

- **Model:** A `enabled/disabled` flag per `(agent_id, tenant_id?)` tuple in Postgres + Redis (for fast read).
- **Behavior:** Agent Runtime checks the flag before every invocation. Disabled = immediate refusal; the workflow surfaces a "blocked by kill switch" state to the UI.
- **Control:** Operable by `devsecops` role only via API endpoint; two-person approval (Section 7.2) required for global (cross-tenant) disables.
- **Drill:** Quarterly tabletop exercise validates operation (Training Guide Lab L7).

### 7.12 AI Risk Register (C15) — BR-F-1208

- A markdown file in the governance repo (`governance/risk-register.md`) with structured front-matter per risk: id, owner, likelihood, impact, mitigation, last-reviewed, status.
- Quarterly review meeting produces a PR with the updated register; merge requires Security & Compliance approval.
- Linked from the Web UI risk-register page (read view).

### 7.13 Approval Workflow Service (C16) — BR-F-202, BR-F-403, BR-F-1003

- Backed by Temporal workflows that emit a "pending approval" signal.
- The Web UI lists pending approvals filtered by role.
- Approval action posts to API, which writes to audit log and signals the workflow to resume.
- Notifications via Slack/Teams adapter (C21) to the approver group.

### 7.14 Eval Harness (C17, C18) — BR-F-1203 to 1205

- **Base:** `inspect-ai` framework.
- **Five layers (BR-F-1203):**
  1. **Unit evals** — fast (<10 min) per-skill golden tasks; runs on every PR in C7 and C10.
  2. **Task evals** — agent end-to-end; nightly.
  3. **Integration evals** — multi-agent pipelines on synthetic engagements; weekly.
  4. **Production evals** — sample of real outputs reviewed by senior engineers; results flow back into goldens.
  5. **Red-team evals** — adversarial inputs incl. prompt injection (OWASP LLM Top 10); on every C7/C10 PR.
- **Judge:** Opus as judge for Sonnet outputs; human spot-check on 5–10% of samples.
- **Regression policy (BR-F-1205):** Configured per agent; default rule blocks merge if golden-set pass-rate drops >2 percentage points.
- **Results store (C18):** Postgres time-series tables for trend analysis; surfaced to platform dashboards.

### 7.15 Telemetry / Observability (C19) — BR-NF-301, BR-F-1001, BR-F-1002

- **Instrumentation:** OpenTelemetry SDKs in all platform services. Span attributes include `tenant_id`, `engagement_id`, `agent_id`.
- **Platform-internal observability:** Datadog (default for Opteamix-hosted control plane) OR self-hosted Grafana + Tempo + Loki + Mimir if cost-justified.
- **Per-engagement observability** (Observability Wirer agent's output): exports to whatever stack the client mandates via the adapter (BR-I-108).
- **SLOs (Platform control plane):**
  - API availability: 99.5% Phase 1, 99.9% Phase 2.
  - p95 API latency: < 500 ms for non-agent operations.
  - Agent invocation success rate: ≥ 99% excluding model-side failures.
- **Alerts → runbooks:** Every alert links to a runbook entry (BR-F-1001).

### 7.16 Tenant Provisioning Service (C20) — BR-F-1209, BR-NF-101, BR-NF-801

Wraps Terraform + cloud APIs + Vault + Anthropic API + SCM API to provision, on engagement creation:
1. Per-tenant cloud account/subscription/project (AWS Org account / Azure subscription / GCP project).
2. Per-tenant SCM repo (GitHub org, GitLab group, or Azure DevOps project).
3. Per-tenant Vault namespace.
4. Per-tenant Anthropic API key (via Anthropic enterprise admin API).
5. Per-tenant Postgres schema (for vector + metadata).
6. Per-tenant S3 prefix for audit logs and artifacts.
7. Tenant entry in control-plane DB with isolation metadata.

Provisioning is itself a Temporal workflow with idempotent activities. Failure leaves a partial state visible in the UI for manual remediation.

### 7.17 Integration Adapters (C21)

Each adapter implements a small Python contract:

```python
class CICDAdapter(Protocol):
    def configure_pipeline(self, repo: Repo, pipeline: Pipeline) -> AdapterResult: ...
    def trigger_build(self, repo: Repo, ref: str) -> BuildHandle: ...
    def get_status(self, handle: BuildHandle) -> BuildStatus: ...

class ObservabilityAdapter(Protocol):
    def create_dashboard(self, repo: Repo, spec: DashboardSpec) -> DashboardHandle: ...
    def create_alert(self, repo: Repo, spec: AlertSpec) -> AlertHandle: ...
```

Adapters for Phase 1: GitHub, GitHub Actions, Jira, Datadog, Slack. Additional adapters added as engagements onboard new client tooling.

---

## 8. Data Architecture

### 8.1 Storage Inventory

| Store | Technology | Contents | Tenant Isolation |
|---|---|---|---|
| Control DB | PostgreSQL 16 | Engagements, users, roles, kill-switch flags, approval state, eval results | Shared schema; row-level filter on `tenant_id` |
| Tenant DB | PostgreSQL 16 (schema per tenant) | Vector index (pgvector), tenant-private metadata | Schema-per-tenant; separate connections |
| Audit log | S3 Object Lock | Audit records + hashed input/output blobs | Prefix per tenant; SSE-KMS with per-tenant key |
| Artifacts | S3 | spec.yaml, ADRs, PR diffs, generated docs | Prefix per tenant |
| Secrets | Vault | Per-tenant Anthropic API keys, cloud credentials, third-party tokens | Namespace per tenant |
| Cache | Redis | Prompt cache hints, rate-limit counters | Key-prefixed by tenant |

### 8.2 Core Schemas (illustrative)

**`spec.yaml`** (engagement spec; lives in engagement repo):

```yaml
schemaVersion: "1.0"
engagement:
  name: string
  domain: string
  intendedArchitecturePattern: string         # ref to patterns/
  technologyStack: [string]
  cloudProvider: aws|azure|gcp|hybrid
  securityClassification: T1|T2|T3|T4
  complianceRequirements: [SOC2|ISO27001|HIPAA|GDPR|...]
  scalabilityExpectations:
    targetRPS: int
    targetConcurrentUsers: int
  performanceSLAs:
    p95LatencyMs: int
    availability: "99.9%"
stories:
  - id: string
    title: string
    description: string
    acceptanceCriteria: [string]
    securityTier: T1|T2|T3|T4
    dataSensitivity: string
    nfrs: { ... }
ambiguities:
  - { id, description, blocking: bool, resolution: null|string }
assumptions:
  - { id, description, initialedBy: string|null }
integrationTouchpoints: [...]
```

**`engagement.yaml`** (control-plane metadata; in engagement repo + DB):

```yaml
engagementId: string
tenantId: string
clientId: string
scaffoldTemplate:
  name: string
  version: semver
patternsApplied:
  - { name: string, version: semver }
createdAt: ISO-8601
status: intake|architecture|active|paused|closed
ownedBy:
  tm: user-id
  principalArchitect: user-id
```

**Audit record schema:** See §7.10.

**Eval result schema (Postgres):**

```sql
CREATE TABLE eval_results (
  id UUID PRIMARY KEY,
  agent_id TEXT NOT NULL,
  agent_version TEXT NOT NULL,
  model_id TEXT NOT NULL,
  model_version TEXT NOT NULL,
  eval_layer TEXT NOT NULL,             -- unit|task|integration|production|red-team
  eval_suite TEXT NOT NULL,
  total_tasks INT NOT NULL,
  passed_tasks INT NOT NULL,
  pass_rate REAL NOT NULL,
  baseline_pass_rate REAL,              -- to compute regression
  ran_at TIMESTAMPTZ NOT NULL,
  triggered_by TEXT NOT NULL,           -- pr|nightly|manual
  details_uri TEXT                      -- pointer to full inspect-ai run artifact
);
```

### 8.3 Data Classification & Handling (BR-D-101..107)

| Tier | Where allowed | Provider boundary |
|---|---|---|
| T1 Public | All stores | Sent to model provider freely |
| T2 Internal | Control + tenant stores | Sent to provider with logging |
| T3 Confidential | Tenant store only | Sent under ZDR; logged + hashed |
| T4 Restricted | Tenant store only; encryption at rest with per-tenant KMS key | **Never** sent to provider without explicit per-record approval (BR-D-102) |

Classification is enforced by:
1. Static classifier at intake (BR-D-101).
2. Pre-prompt redactor/blocker for T4 (BR-D-104).
3. Vector index ingestion filter (BR-F-1212).

---

## 9. API & Interface Specifications

### 9.1 Public APIs
- Control API (REST, OpenAPI 3.1; see §7.1).
- Audit API (read-only; auditor role).
- Eval API (read-only; platform-engineer role for writes).
- Approval API (TM, Principal Architect, DevSecOps, Senior Engineer roles for writes).

### 9.2 Webhooks Received
- SCM commit/PR webhooks → triggers vector reindex and downstream agent runs.
- CI build status webhooks → updates engagement state in workflow engine.
- Observability alerts → triggers Ops Triage agent.

### 9.3 Outbound Integration Adapters
See §7.17. Each adapter has a minimum versioned contract and an integration test suite.

### 9.4 Anthropic API Usage
- All calls via the per-tenant API key.
- Prompt caching enabled with cache breakpoints around: patterns block, scaffold block, spec block.
- Streaming used for long-form agent outputs to surface progress in the UI.
- Tool use (function calling) used for the agent tool allow-lists.
- Per-request headers carry tenant_id, agent_id, agent_version for provider-side traceability.

---

## 10. Infrastructure & Deployment

### 10.1 Topology

- **Control plane** runs in Opteamix-owned AWS account in a single primary region (Phase 1: `us-east-1` or `eu-west-1` per Opteamix preference). Active-passive DR to a second region by end Phase 2.
- **Per-tenant resources** in tenant cloud accounts (separate AWS accounts within the Opteamix Organization; or Azure subscriptions / GCP projects).
- **Network:** Control plane → tenant resources via cross-account IAM + VPC peering or PrivateLink; default-deny outbound from agent runners except for: Anthropic API endpoint, allow-listed integration endpoints, tenant resources.

### 10.2 Kubernetes Design

- One platform Kubernetes cluster per region (EKS).
- Agent runner pods are short-lived `Job`s, one per invocation, with:
  - Resource limits (typically 2 CPU / 4 GB).
  - Network policies (egress allow-list).
  - Service account scoped to tenant via OIDC-issued tokens (no static cloud credentials).
  - Read-only root filesystem; writable tmpfs only for workspace.
- Long-running services (API, workflow workers, eval runners) deployed as standard `Deployment` resources with HPA.

### 10.3 Per-Tenant Isolation Controls (BR-NF-101)

| Control | Mechanism |
|---|---|
| Separate cloud account/subscription | AWS Organizations / Azure Management Groups |
| Separate SCM repo + permissions | GitHub org or repo-level RBAC |
| Separate Anthropic API key | Anthropic admin API per tenant |
| Separate Vault namespace | Vault namespace API |
| Separate Postgres schema | Schema + DB role per tenant |
| Separate S3 prefix + KMS key | Bucket policy + SSE-KMS with per-tenant CMK |
| Separate vector index | Schema-per-tenant in pgvector |
| Network isolation | VPC + security group; egress allow-list per tenant |
| Quarterly control test | Automated cross-tenant access probe; results to AI Risk Register |

### 10.4 Tenant Lifecycle

| Stage | Action | Owner |
|---|---|---|
| Provision | Run `TenantProvisioningWorkflow` via C20 | DevSecOps + Platform Eng |
| Operate | Per-engagement use | Engagement team |
| Pause | Disable kill switches; preserve audit | DevSecOps |
| Close | Run `TenantClosureWorkflow`: revoke keys, archive audit to long-term store, schedule purge per BR-D-107 | DevSecOps + Head of Delivery |

### 10.5 Deployment & Release

- **Platform release cadence:** Continuous deployment to staging; promotion to production weekly on Tuesday/Thursday with change-window discipline.
- **Agent release cadence:** A change to an agent prompt/model is a PR against C7 that must pass eval gates (BR-F-1205); production rollout is per-tenant with optional canary.
- **Pattern/scaffold releases:** Semantic versioning; engagements pin a version at scaffold time and only upgrade on explicit re-scaffold or migration.

---

## 11. Security Design

Mapped to BRD §5 of the actor model's Security Model and BR-NF-101 to 110.

### 11.1 Authentication & Authorization
- OIDC SSO via Okta/Entra ID for human users.
- mTLS between platform services.
- Workload identity (OIDC-issued short-lived tokens) for service-to-cloud auth — no static credentials in agent pods.

### 11.2 Tenant Isolation
See §10.3.

### 11.3 Threat Controls

| Threat (per actor model) | Control |
|---|---|
| Prompt injection | Treat all repo/BRD/dep/user content as untrusted; red-team eval suite (BR-NF-103); least-privilege tools (§7.4); pre-prompt sanitization for known injection patterns |
| Data exfiltration | ZDR with provider (BR-NF-102); audit log of every model call; egress allow-list at network layer; T4 redaction (BR-D-102, BR-D-104) |
| Supply chain via AI | Approved-libraries gate (BR-F-505); dependency scanning (BR-I-110); license scanning (BR-I-112) |
| IP/license contamination | License scan gate on every PR; provenance tags in commits (BR-F-705); provider terms with training-data assurances |
| Insecure output | SAST gate; mandatory tests; mutation testing; AI Code Reviewer pass |
| Capability creep | Tool allow-list per agent (§7.4); changes require two-person approval (§7.2) |
| Audit gap | Append-only audit with hash chain (§7.10); 100% traceability KPI (K7); replayability spot-check (BR-NF-603) |

### 11.4 Encryption
- **At rest:** SSE-KMS on S3 with per-tenant CMK; PostgreSQL TDE; Vault transit engine for application secrets.
- **In transit:** TLS 1.3 mandated; mTLS between platform services.
- **Key rotation:** Tenant CMKs rotated annually; Anthropic keys rotated per provider recommendation.

### 11.5 Compliance Mapping
- **SOC 2 Type II** (BR-NF-106): control evidence collection automated where possible; quarterly internal audit.
- **ISO 27001** (BR-NF-107): control mapping doc maintained alongside risk register.
- **HIPAA** (BR-NF-108): tier-1 healthcare engagements deployed in HIPAA-compliant region with BAA in place; T4 PHI never crosses provider boundary.
- **GDPR** (BR-NF-109): data flow doc per tenant; right-to-delete implemented (BR-D-107).
- **EU AI Act** (BR-NF-110): each agent classified per Act risk tiering; high-risk agents gated to Phase 3.

### 11.6 Incident Response (AI-specific)
- **Runbooks** in `runbooks/incidents/` covering: agent-produced wrong action, prompt-injection suspected, model regression in production, data leak suspected.
- **Kill switch** as first containment action (§7.11).
- **Forensics:** Audit log replay reproduces exactly what the agent saw and did.

---

## 12. Performance & Scalability Design

### 12.1 Performance Targets (BR-NF-201..206)

Mapped to architectural choices:

| Target | Mechanism |
|---|---|
| Intake p95 ≤ 5 min (BR-NF-201) | Sonnet model; prompt caching for spec template; streaming UI updates |
| Architect p95 ≤ 10 min (BR-NF-202) | Opus; pattern context cached |
| Scaffolder p95 ≤ 30 min (BR-NF-203) | Templated generation; LLM only for variable bits; parallel CI bring-up |
| Implementer p95 ≤ 20 min (BR-NF-204) | Sonnet default; Opus for `hard`; cached code context |
| Code Reviewer p95 ≤ 3 min on 500-LOC PR (BR-NF-205) | Opus; cached patterns and conventions |
| Security Reviewer p95 ≤ 5 min triage (BR-NF-206) | Opus; cached OWASP/compliance map |

### 12.2 Scalability Targets (BR-NF-401, 402)

- **Horizontal scaling:** Stateless API and workflow workers scale via HPA on CPU/queue depth.
- **Agent concurrency:** K8s Jobs are independent; concurrency cap per tenant via Redis token bucket to control provider-side rate limits and cost.
- **Database:** Vertical scaling for control DB; per-tenant Postgres schemas isolate noisy neighbors.

### 12.3 Availability (BR-NF-301, 302)
- Phase 1: 99.5% — single-region HA, multi-AZ.
- Phase 2: 99.9% — active-passive across regions; provider failover (Anthropic ↔ Bedrock-hosted Anthropic ↔ secondary provider).

---

## 13. Cost & Capacity Model

### 13.1 Cost Levers
- **Model tiering** (BR-NF-503): Haiku for trivial doc generation; Sonnet default; Opus only for Architect, Code Reviewer, Security Reviewer, and `hard` Implementer tasks. Spend-mix policy monitored in BI.
- **Prompt caching** (BR-NF-501): patterns block, scaffold block, and spec block are the cached prefixes; target ≥ 60% cache hit on long-context agents.
- **Token budgets** (BR-NF-502): per-engagement budget set at provisioning; alerts at 80%/100% via Slack to TM + Finance.
- **Eval cost cap:** Nightly evals capped by token budget; production evals sample-based.

### 13.2 Capacity Model (Phase-by-Phase)

| Phase | Concurrent engagements | Concurrent agent invocations | Daily model spend ceiling |
|---|---|---|---|
| 1 | 5 | 50 | TBD by Finance — initial budget request §17 |
| 2 | 25 | 250 | Scaled per Phase 1 unit economics |
| 3 | 100 | 1000 | Scaled |

---

## 14. Testing Strategy (Platform-Level)

### 14.1 Test Pyramid

- **Unit tests** for control-plane services and adapter contracts.
- **Component tests** with fixture model responses for agent runtime.
- **Integration tests** against ephemeral tenants in a staging cloud account.
- **End-to-end tests** running the full 11-stage flow on a canary engagement nightly.
- **Performance tests** monthly against perf targets.
- **Chaos tests** monthly: provider outage, kill switch, workflow worker failure.

### 14.2 Agent Behavior Tests
The eval harness (§7.14) is the agent test suite. Functional regression of the platform code does not catch model regressions — evals do.

### 14.3 Acceptance Mapping
Every BRD acceptance criterion (BRD §15) maps to a test or evidence artifact in the test plan. Traceability matrix in Appendix B.

---

## 15. Deployment & Release Process

### 15.1 Platform CI/CD
- GitHub Actions workflows: lint → unit tests → build → integration tests → deploy to staging → eval gates → manual promotion to prod.
- Promotion to prod requires green eval suite for any changed agent.

### 15.2 Tenant Onboarding
- Self-service tenant creation by TM (with Principal Architect approval for any non-standard pattern/scaffold combo).
- Pre-flight checklist auto-run: AI Risk Register reviewed, training cohort confirmed, client contract amended (BR-A5), client tooling adapters verified.

### 15.3 Rollback Posture
- Platform releases: feature-flag gated for any risky change; instant rollback via flag.
- Agent releases: per-tenant canary; full rollback via revert + re-eval.
- Tenant deploys (engagement code): standard CI/CD rollback patterns (blue/green or canary depending on engagement stack).

---

## 16. Risk-Driven Technical Decisions

Maps key BRD risks (BRD §13) to technical design choices:

| BRD Risk | Technical decision |
|---|---|
| R1 Model regression | Eval harness gating every prompt/model change; multi-provider failover Phase 2 |
| R2 Prompt injection | Tool allow-list per agent; red-team eval suite; pre-prompt sanitization |
| R3 IP/license contamination | License scan gate; provenance tagging; provider ZDR + training-data terms |
| R4 Architecture hallucination | Constraints checklist in Architect prompt; mandatory Principal Architect approval workflow |
| R5 Client refuses AI artifacts | Adapter architecture means platform integrates with any client stack; human-only fallback path supported by disabling specific agents per tenant |
| R6 Cost overrun | Model tiering policy enforced; per-tenant token budgets; prompt caching |
| R7 Talent gap | Buy + extend strategy minimizes build surface; Training Guide includes Platform Engineer track |
| R8 Audit failure | Immutable audit log with hash chain; 100% K7 traceability requirement enforced architecturally |
| R9 Provider lock-in | Provider abstraction layer in Agent Runtime (Phase 2) |
| R10 Regulatory shift | Modular agent design enables per-agent disablement; EU AI Act risk classification per agent |

---

## 17. Open Technical Decisions (TBDs)

Tracked here until resolved; each has an owner and target date.

| ID | Decision | Owner | Target |
|---|---|---|---|
| TBD-1 | Backend language for control plane: Python (recommendation) vs Node | Head of Platform Eng | Phase 1 week 2 |
| TBD-2 | Self-hosted vs Temporal Cloud | Head of Platform Eng | Phase 1 week 4 |
| TBD-3 | Selected secondary model provider (BR-I-103) | CTO + Head of Platform Eng | End Phase 1 |
| TBD-4 | Phase-2 vector store (Pinecone vs Weaviate vs OpenSearch) | Platform Eng | Phase 2 entry |
| TBD-5 | Embedding model final selection (text) | Platform Eng | Phase 1 week 6 |
| TBD-6 | Daily/per-tenant model spend ceiling | Finance + CTO | Phase 1 kickoff |
| TBD-7 | Self-hosted observability stack vs Datadog for platform-internal | Platform Eng + Finance | Phase 1 week 6 |
| TBD-8 | Vault vs cloud-native secrets manager (AWS Secrets Manager) | DevSecOps | Phase 1 week 4 |

---

## 18. Appendix A — BRD-to-TSD Traceability Matrix

| BRD ID | BRD Subject | TSD Section / Component |
|---|---|---|
| BR-F-101..105 | Intake & Spec Management | §7.4 (Intake Analyst), §7.10 (audit), §8.2 (spec.yaml schema) |
| BR-F-201..205 | Architecture Decision | §7.4 (Architect), §7.13 (Approval Workflow), §7.6 (Patterns Library) |
| BR-F-206..208 | Vendor-neutral architecture proposals, AI provider abstraction, vendor-specific exception process | §4.2 Principle 7, §7.4.1 (Architect vendor-neutrality contract), §7.6 (PAL in patterns) |
| BR-F-301..306 | Project Scaffolding | §7.4 (Scaffolder), §7.7 (Scaffold Templates) |
| BR-F-401..404 | Feature Planning | §7.4 (Feature Planner), §7.3 (Workflow Engine) |
| BR-F-501..506 | Feature Implementation | §7.4 (Implementer), §7.10 (audit tagging), §6.1 (model tiering) |
| BR-F-601..605 | Test Generation | §7.4 (Test Generator), §14 (mutation testing) |
| BR-F-701..705 | Security Review | §7.4 (Security Reviewer), §11 (security design), §7.17 (scanner adapters) |
| BR-F-801..804 | Code Review | §7.4 (Code Reviewer); separate process by tool allow-list |
| BR-F-901..903 | Documentation | §7.4 (Doc Writer); model tiering via §6.1 |
| BR-F-1001..1005 | Observability & Release | §7.15 (telemetry), §15 (deploy), §7.4 (Observability Wirer) |
| BR-F-1101..1103 | Operations Triage | §7.4 (Ops Triage); no autonomous prod write per §11.6 |
| BR-F-1201 | Approved-Patterns Library | §7.6 |
| BR-F-1202 | Scaffold Templates | §7.7 |
| BR-F-1203..1205 | Eval Harness, Golden Tasks, Regression Policy | §7.14 |
| BR-F-1206 | Audit Log | §7.10 |
| BR-F-1207 | Kill Switch | §7.11 |
| BR-F-1208 | AI Risk Register | §7.12 |
| BR-F-1209 | Tenant Isolation | §10.3, §7.16 |
| BR-F-1210 | RAG / Knowledge Layer | §7.9 |
| BR-F-1211 | Prompt Template Library | §7.8 |
| BR-F-1212 | Vector Store & Lineage | §7.9, §8.1 |
| BR-F-1213 | Governance Areas | §7.6 (patterns), §11 (security policies), §10 (infra policies), §7.5 (prompt governance) |
| BR-NF-101..110 | Security & Compliance | §11 |
| BR-NF-201..206 | Performance | §12.1 |
| BR-NF-301..302 | Availability | §12.3, §10.1 |
| BR-NF-401..402 | Scalability | §12.2 |
| BR-NF-501..503 | Cost | §13 |
| BR-NF-601..603 | Auditability | §7.10 |
| BR-NF-701..702 | Platform Portability | §6.1 (multi-provider), §10.1 (multi-cloud) |
| BR-NF-703..705 | Generated Application Portability (PAL + LLM portability + swap test) | §4.2 Principle 7, §7.6 (PAL), §7.7 (scaffold vendor-neutral instantiation), §7.4.1 (Architect contract) |
| BR-NF-801 | Data Residency | §10.1, §8.1 |
| BR-I-101..119 | External Interfaces | §6.1, §7.17 |
| BR-D-101..107 | Data Requirements | §8.3, §7.9 (vector ingestion), §10.4 (closure) |

---

## 19. Appendix B — Acceptance-to-Test Mapping

| BRD Acceptance Criterion | TSD Test / Evidence |
|---|---|
| A1 spec.yaml schema published | OpenAPI + JSON Schema published in Control API; CI lints against it |
| A2 5 sample BRDs processed | Integration test fixture set; nightly E2E |
| A3 ≥10 approved patterns | Patterns repo content + CI count check |
| A4 Architect→PA approval walkthrough | E2E test using staging tenant |
| A5 2 scaffold templates green-CI | Scaffolds repo + nightly E2E |
| A6 ≥10 sample stories end-to-end | E2E test suite |
| A7 First-pass acceptance ≥ 55% | Eval harness production eval results |
| A8 Mutation score ≥ 60% | Test Generator eval + engagement mutation report |
| A9 Zero critical findings | Security CI gate logs |
| A10 Red-team eval operational | Eval harness red-team layer with documented pass rate |
| A11 OpenAPI doc updates | CI gate on public API change |
| A12 Alerts have runbooks | CI gate on alert rule changes |
| A13 50% sev-3/4 triaged in 5 min | Telemetry on Ops Triage agent latency |
| A14 100% traceability | Audit log coverage metric |
| A15 Per-tenant isolation control test | Quarterly automated probe |
| A16 AI Risk Register quarterly review | Calendar + governance repo PR history |

---

## 20. Approval & Sign-Off

| Role | Name | Signature | Date |
|---|---|---|---|
| Head of Platform Engineering | _________________________ | _________________________ | __________ |
| Chief Technology Officer | _________________________ | _________________________ | __________ |
| Principal Architects (delegate) | _________________________ | _________________________ | __________ |
| Head of Security & Compliance | _________________________ | _________________________ | __________ |
| Head of DevSecOps (delegate) | _________________________ | _________________________ | __________ |

---

*End of Technical Specification Document.*
