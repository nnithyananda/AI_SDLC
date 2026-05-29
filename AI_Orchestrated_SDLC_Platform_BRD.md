# Business Requirements Document
## AI-Orchestrated SDLC Platform

---

## 1. Document Control

| Field | Value |
|---|---|
| Document Title | AI-Orchestrated SDLC Platform — Business Requirements Document |
| Version | 0.3 (Draft for review) |
| Status | Draft |
| Prepared For | Opteamix |
| Document Owner | Head of Platform Engineering, Opteamix |
| Primary Approver | CTO, Opteamix |
| Secondary Approvers | Head of Engineering, Head of Security & Compliance, Head of Delivery, Head of Finance |
| Distribution | Restricted — Opteamix Internal (Engineering Leadership, Platform Team, Security, PMO, L&D) |
| Effective Date | TBD upon approval |
| Review Cadence | Quarterly until v1.0; then semi-annual |

### Change Log
| Version | Date | Author | Change Summary |
|---|---|---|---|
| 0.1 | 2026-05-13 | Platform Engineering | Initial draft built on approved actor model |
| 0.2 | 2026-05-13 | Platform Engineering | Incorporated requirements-relevant content from companion hackathon strategy doc: expanded intake schema, enumerated initial reference architectures and per-pattern elements, added reusable prompt template library and vector-store strategy requirements, added Architecture Compliance KPI (K9), added Autonomy Matrix, added SonarQube and Bicep to integrations |
| 0.3 | 2026-05-13 | Platform Engineering | Added vendor-neutrality of generated applications as a first-class principle and scope item; added Architecture Decision FRs (BR-F-206 to 208), Patterns/Scaffold abstraction requirements (extended BR-F-1201 and BR-F-1202), generated-application Portability NFRs (BR-NF-703 to 705); emphasized AI model/provider portability via abstraction; added Glossary entry |

---

## 2. Executive Summary

Opteamix is establishing an **AI-Orchestrated SDLC Platform** — a governed, internal engineering operating platform in which specialized AI agents execute the repeatable work of the software development lifecycle while human architects, technical managers, engineers, and DevSecOps staff retain ownership of intent, governance, and exception handling. The platform's commercial purpose is to multiply the effectiveness of Opteamix delivery teams on client engagements, improving cycle time, consistency, and quality while reducing unit cost per delivered story.

The platform is **not** a horizontal coding assistant; that market is mature and saturated (Claude Code, Cursor, Devin, Copilot Workspace, AWS Q, etc.). Opteamix's value sits in the **opinionated layer** above commodity components: an approved-patterns library, engagement-shaped scaffold templates, domain-specific agent skills, and a disciplined evaluation and governance framework. Foundation models, IDE experience, agent runtime, security scanners, and CI/CD are procured; the differentiated IP is built in-house.

This BRD specifies the functional and non-functional requirements, integrations, data flows, dependencies, risks, phased delivery plan, and acceptance criteria. It is the source of truth from which Platform Engineering will execute and against which PMO, Security, and Finance will measure delivery.

---

## 3. Business Context & Problem Statement

### 3.1 Why Now
Software services delivery is being structurally reshaped by AI. Clients increasingly expect AI-accelerated delivery as table stakes. Competing SI firms are pursuing similar initiatives. The window in which a coherent, governed platform differentiates Opteamix is finite — likely 12–18 months before AI-augmented delivery is commodified across the SI market.

### 3.2 Cost of Inaction
- Loss of pricing power on commodity engagements.
- Talent flight to AI-fluent competitors.
- Reactive ad-hoc AI use across delivery teams without governance, creating compliance and IP exposure.
- Erosion of margin as clients negotiate against generic AI-driven price expectations.

### 3.3 Strategic Fit
The platform is the operationalization of Opteamix's services strategy: standardize delivery patterns, embed governance, accelerate execution, and convert reusable engagement IP into a compounding asset. It directly supports the goal of moving Opteamix up the value chain from staffing to outcome-priced engagements.

### 3.4 Intended Outcome
A platform that, by the end of Phase 2 (6 months from kickoff), demonstrably executes the eleven SDLC stages end-to-end on a real engagement, with measurable improvement against baseline on five named KPIs, and with audit-grade traceability that withstands client security review.

---

## 4. Stakeholders & RACI

### 4.1 Stakeholder Register

| Stakeholder | Interest |
|---|---|
| **CTO** | Strategic ownership, board reporting, final approver |
| **Head of Platform Engineering** | Build and operate the platform |
| **Principal Architects** | Approved-patterns library, agent governance, architectural integrity |
| **Heads of Practice (per vertical)** | Domain-specific skills, client fit |
| **Technical Managers** | Day-to-day engagement supervision using the platform |
| **Engineering Teams** | End users; exception handling and complex work |
| **DevSecOps** | Security, compliance, infrastructure gates, prod approvals |
| **QE Lead** | Test strategy, acceptance criteria, quality gates |
| **Head of Security & Compliance** | Risk register, regulatory alignment, audit |
| **Head of Delivery / PMO** | Engagement portfolio, success metrics, governance reporting |
| **Head of Finance** | Unit economics, budget approval, cost reporting |
| **Head of L&D / HR** | Training rollout, change management |
| **Legal** | IP/licensing of generated code, client contracts |
| **Client Product Owners** | Final business approvals on engagement artifacts (external; in scope only as an interface) |

### 4.2 RACI for Platform Delivery

R = Responsible, A = Accountable, C = Consulted, I = Informed.

| Activity | CTO | Platform Eng | Principal Arch | DevSecOps | QE | PMO | Sec & Compliance | Finance | L&D |
|---|---|---|---|---|---|---|---|---|---|
| Platform vision & scope | A | R | C | C | C | C | C | C | I |
| Functional requirements ownership | I | A/R | C | C | C | C | C | I | I |
| Approved-patterns library | I | C | A/R | C | I | I | C | I | I |
| Agent design & prompts | I | A/R | C | C | C | I | C | I | I |
| Eval harness & golden tasks | I | A/R | C | C | C | I | C | I | I |
| Security model & AI Risk Register | I | C | C | R | I | I | A | I | I |
| CI/CD & infrastructure integration | I | A/R | C | C | I | I | C | I | I |
| Proving engagement execution | I | R | C | C | R | A | C | I | I |
| Cost model & unit economics | A | C | I | I | I | C | I | R | I |
| Training rollout | I | C | C | C | C | I | C | I | A/R |
| Incident response (AI-specific) | I | C | I | A/R | I | I | C | I | I |
| Regulatory mapping & audit | I | C | I | R | I | I | A | I | I |
| Quarterly platform review | A | R | C | C | C | C | C | C | C |

---

## 5. Business Objectives & Success Metrics

### 5.1 Objectives
1. Industrialize the repeatable parts of the SDLC behind governed AI agents.
2. Preserve Opteamix architectural and quality standards through standards-as-code.
3. Convert engagement IP (patterns, scaffolds, skills, evals) into a compounding internal asset.
4. Improve unit economics and cycle time on representative engagement types.
5. Maintain compliance and audit posture acceptable to regulated-industry clients.

### 5.2 Success Metrics (Platform-level KPIs)

Baseline must be measured against current comparable engagements before Phase 2 exit.

| KPI | Definition | Phase 1 Target | Phase 2 Target | Phase 3 Target |
|---|---|---|---|---|
| **K1 — Cycle Time** | Lead time from approved spec to deployed feature, vs. baseline equivalent engagement | -15% | -30% | -45% |
| **K2 — First-Pass PR Acceptance Rate** | % of AI-generated PRs merged without substantive human edits | ≥ 55% | ≥ 70% | ≥ 80% |
| **K3 — Human Edit Volume per AI PR** | LOC added/removed by reviewer per AI-authored PR | ≤ 30 LOC median | ≤ 15 LOC median | ≤ 8 LOC median |
| **K4 — Mutation Score on AI-Generated Tests** | Standard mutation testing score | ≥ 60% | ≥ 70% | ≥ 75% |
| **K5 — Security Finding Density** | Critical+High security findings per 1000 LOC of AI-generated code | ≤ baseline | ≤ 50% of baseline | ≤ 25% of baseline |
| **K6 — Cost per Delivered Story** | Fully-loaded cost (model + labor) per delivered story vs. baseline | ≤ baseline | -25% | -40% |
| **K7 — Auditability Coverage** | % of generated artifacts traceable to agent + prompt version + model version | 100% | 100% | 100% |
| **K8 — Workforce Certification** | % of delivery workforce at Practitioner proficiency or higher | 25% | 60% | 85% |
| **K9 — Architecture Compliance** | % of merged changes conforming to the approved-patterns library without named exception | ≥ 85% | ≥ 92% | ≥ 96% |
| **K10 — Defect Escape Rate** | Production defects per 1000 LOC delivered, vs. baseline | ≤ baseline | -30% | -50% |

K7 is a binary expectation: it is 100% or the platform is not acceptable. K8 is tracked here for visibility; details live in the Training Guide. K9 directly measures the value of the approved-patterns library (BR-F-1201); K10 captures end-to-end quality not visible in pre-merge metrics.

---

## 6. Scope

### 6.1 In Scope
- All eleven SDLC stages of the actor model: Intake, Architecture Decision, Project Scaffolding, Feature Planning, Feature Implementation, Test Generation, Security Review, Code Review, Documentation, Observability & Release, Operations Triage.
- Cross-cutting capabilities: agent governance, evaluation harness, audit & traceability, approved-patterns library, scaffold templates, AI Risk Register.
- Integration with Opteamix's current and approved tool stack (CI/CD, observability, security scanning, IaC, SCM, ticketing, SSO, secrets).
- Multi-tenant isolation for client engagements.
- Internal training, certification, and change management (cross-referenced; specified in the companion Training Guide).
- **Vendor-neutral generation of client applications.** Applications produced by the platform on client engagements are vendor-agnostic by default — including for cloud provider, foundation/AI model provider, database engine, message bus, object storage, and observability backend. Vendor-specific dependencies are permitted only by named exception with architect signature. AI model/provider selection in generated applications is **always** behind an abstraction so the client can swap providers (Anthropic, OpenAI, AWS Bedrock, Azure OpenAI, Google Vertex AI, self-hosted) without rewriting business logic.

### 6.2 Out of Scope
- Building foundation models.
- Building a proprietary IDE.
- Building proprietary SAST/SCA/secret-scanning tools.
- Building a proprietary observability stack.
- General-purpose chatbots, internal productivity bots not aligned to the SDLC.
- Client-facing self-service portals (deferred to Phase 3 evaluation).
- Replacing client-mandated tools (the platform integrates with whatever the client requires).

### 6.3 Future Scope (post-Phase-3 evaluation)
- Autonomous remediation in production (today: AI proposes, human authorizes).
- Cross-engagement learning loops (memory layer across tenants, subject to legal/IP review).
- Client-facing portal for engagement intake.
- Programmatic enablement of contract-priced outcome engagements.

---

## 7. Functional Requirements

ID scheme: `BR-F-XXX`. Each requirement: **Statement**, **Actor**, **Trigger**, **Acceptance Criterion**, **Priority** (Must / Should / Could), **Phase**.

### 7.1 Intake & Spec Management (BR-F-100s)

| ID | Statement | Actor | Trigger | Acceptance Criterion | Priority | Phase |
|---|---|---|---|---|---|---|
| BR-F-101 | Parse BRDs/user stories into a structured `spec.yaml` containing: project name, domain, intended architecture pattern, technology stack, target cloud provider, security classification, compliance requirements, scalability expectations, performance SLAs, integration touchpoints, user stories with acceptance criteria, NFRs, security tier, data sensitivity | Intake Analyst agent | New engagement kickoff | Output validates against `spec.yaml` JSON schema v1; 100% of stories have acceptance criteria; all intake fields present or explicitly marked `not-applicable` | Must | 1 |
| BR-F-102 | Flag ambiguities as a discrete `ambiguities[]` block requiring human resolution before downstream agents run | Intake Analyst agent | During intake parsing | No downstream agent may execute while `ambiguities[]` contains unresolved entries | Must | 1 |
| BR-F-103 | Require an explicit `assumptions[]` block when the agent fills gaps, with human initialing before sign-off | Intake Analyst agent + TM | At intake completion | TM signature recorded in spec metadata | Must | 1 |
| BR-F-104 | Assign a security tier (T1–T4, where T4 = highest sensitivity, aligned with the data classification scheme in §10.1) and data sensitivity classification to each story | Intake Analyst agent | At intake | 100% of stories classified; tier T3+T4 require Security review before Architecture stage | Must | 1 |
| BR-F-105 | Version `spec.yaml` in the engagement repo with full change history | Platform | Every modification | Git history available; diff readable | Must | 1 |

### 7.2 Architecture Decision Support (BR-F-200s)

| ID | Statement | Actor | Trigger | Acceptance Criterion | Priority | Phase |
|---|---|---|---|---|---|---|
| BR-F-201 | Propose 2–3 candidate architectures scored against NFRs and the approved-patterns library | Architect agent | Approved `spec.yaml` | Each candidate has explicit tradeoffs, NFR scoring, dependency analysis | Must | 1 |
| BR-F-202 | Require Principal Architect approval before Architecture stage exits | Principal Architect | Architecture candidates ready | Signed ADR recorded in `governance/adr/` | Must | 1 |
| BR-F-203 | Enforce conformance to the approved-patterns library; deviations require named exception with Principal Architect signature | Architect agent + Principal Architect | Each architecture decision | Deviation log entry exists or no deviation present | Must | 1 |
| BR-F-204 | Maintain a fixed constraints checklist that the agent must address explicitly in each architecture proposal | Architect agent | Each proposal | All checklist items addressed in proposal output | Must | 1 |
| BR-F-205 | Record approved architecture decision as an ADR with reference back to spec story IDs | Architect agent + Principal Architect | ADR sign-off | Bi-directional traceability between spec and ADR | Must | 1 |
| BR-F-206 | Propose architectures that are vendor-agnostic by default across cloud provider, AI/foundation model provider, database engine, message bus, object storage, and observability backend. Vendor-specific dependencies surface as explicit, named choices with documented justification in the ADR | Architect agent | Each proposal | Each candidate identifies vendor-specific dependencies if any; ADR records explicit accept/reject of each | Must | 1 |
| BR-F-207 | For any application capability that uses AI/foundation models, mandate a provider abstraction so the deployed application can swap AI providers (Anthropic, OpenAI, AWS Bedrock, Azure OpenAI, Google Vertex AI, self-hosted, etc.) without rewriting business logic | Architect agent + Implementer agent | AI-using feature designed or implemented | Application code routes model calls through a provider-agnostic interface defined in the patterns library; at least one alternate-provider configuration is verified at scaffold time | Must | 1 |
| BR-F-208 | Vendor-specific feature use (e.g., a managed service unique to one cloud) requires a named exception in the ADR with Principal Architect signature, the business rationale, and the lock-in mitigation plan | Architect agent + Principal Architect | Vendor-specific dependency proposed | Exception recorded; mitigation plan present | Must | 1 |

### 7.3 Project Scaffolding (BR-F-300s)

| ID | Statement | Actor | Trigger | Acceptance Criterion | Priority | Phase |
|---|---|---|---|---|---|---|
| BR-F-301 | Generate engagement repository from approved scaffold templates with versioned template identifier recorded; outputs include Git repository, project structure, Dockerfile and compose/Helm artifacts as applicable, baseline backend/frontend skeletons | Scaffolder agent | Signed ADR | Repo exists with template version recorded in `engagement.yaml`; container/orchestration artifacts present and valid | Must | 1 |
| BR-F-302 | Provision baseline CI/CD with build, test, SAST, dependency scan, secret scan, license scan, code-quality scan (SonarQube or equivalent), deploy stages | Scaffolder agent | Repo creation | CI green on empty scaffold; all scans wired and passing | Must | 1 |
| BR-F-303 | Provision baseline IaC from approved Terraform (default) or Bicep (Azure-targeted engagements) module library, planning cleanly against sandbox env | Scaffolder agent | Repo creation | `terraform plan` / `az bicep build` exits 0 against sandbox | Must | 1 |
| BR-F-304 | Wire baseline observability: structured logs, metrics, tracing instrumentation hooks | Scaffolder agent | Repo creation | Observability boilerplate present and operational against sandbox | Must | 1 |
| BR-F-305 | Generate baseline README, CONTRIBUTING, ADR folder structure, runbook stub | Scaffolder agent | Repo creation | Documents present and conformant to template | Must | 1 |
| BR-F-306 | Prefer template + parameter generation over LLM generation for any deterministic artifact | Scaffolder agent | Repo creation | Audit shows LLM generation only where parameterized template insufficient | Must | 1 |

### 7.4 Feature Planning (BR-F-400s)

| ID | Statement | Actor | Trigger | Acceptance Criterion | Priority | Phase |
|---|---|---|---|---|---|---|
| BR-F-401 | Decompose stories into tasks identifying affected components, with explicit reuse search against existing code | Feature Planner agent | Story selected for delivery | Plan output references existing utilities by file path; new abstractions justified | Must | 1 |
| BR-F-402 | Produce an approach note flagging the riskiest assumption and identifying tests to write | Feature Planner agent | During planning | Approach note attached to story; risk explicit | Must | 1 |
| BR-F-403 | Route high-complexity/cross-cutting stories to TM/Principal Architect approval before Implementer runs | Feature Planner agent + TM | Complexity threshold breached | Approval recorded in story metadata | Must | 1 |
| BR-F-404 | Permit low-complexity story auto-flow to Implementer without per-story approval | Feature Planner agent | Below complexity threshold | Audit log records auto-flow decision | Should | 2 |

### 7.5 Feature Implementation (BR-F-500s)

| ID | Statement | Actor | Trigger | Acceptance Criterion | Priority | Phase |
|---|---|---|---|---|---|---|
| BR-F-501 | Implement features in a dedicated branch, run local unit and integration tests, open PR with summary | Implementer agent | Approved approach | PR exists with green CI, summary references story ID(s) | Must | 1 |
| BR-F-502 | Require integration tests to pass, not only unit tests, before PR open | Implementer agent | Pre-PR | CI policy enforces integration test stage | Must | 1 |
| BR-F-503 | Include a verification artifact (curl trace, screenshot, or recorded demo) in PR for user-visible features | Implementer agent | User-visible feature changes | Artifact present in PR description | Should | 1 |
| BR-F-504 | Tag every commit and PR with agent ID, prompt version hash, model + version | Implementer agent + Platform | Every commit | Tagging present in commit trailer / PR metadata | Must | 1 |
| BR-F-505 | Reject new dependencies not on the approved-libraries list unless human-approved exception | Implementer agent + DevSecOps | New dependency added | CI gate blocks unapproved deps | Must | 1 |
| BR-F-506 | Use Opus-tier model for tasks flagged as "hard" by Feature Planner; default to Sonnet otherwise | Implementer agent | Task complexity routing | Model selection logged | Should | 2 |

### 7.6 Test Generation (BR-F-600s)

| ID | Statement | Actor | Trigger | Acceptance Criterion | Priority | Phase |
|---|---|---|---|---|---|---|
| BR-F-601 | Generate unit tests on implementation, integration tests from spec, contract tests for API boundaries, E2E tests from acceptance criteria | Test Generator agent | Implementation PR open | Each test class present where applicable | Must | 1 |
| BR-F-602 | Run mutation testing analysis and report mutation score | Test Generator agent | Post-test generation | Mutation report attached to PR | Must | 1 |
| BR-F-603 | Generate tests from the spec, not solely from the implementation, where spec coverage permits | Test Generator agent | Test generation | Spec-derived test count tracked and reported | Must | 1 |
| BR-F-604 | Enforce minimum line coverage (configurable, default 80%) AND critical-path branch coverage AND mutation score threshold (default 60% Phase 1, escalating) | Platform CI | Every PR | CI fails PR if thresholds unmet | Must | 1 |
| BR-F-605 | QE Lead review and exploratory-test addendum required before merge for security-tier T3+T4 stories | Test Generator agent + QE Lead | Pre-merge for tier T3+T4 | QE sign-off recorded in PR | Must | 1 |

### 7.7 Security Review (BR-F-700s)

| ID | Statement | Actor | Trigger | Acceptance Criterion | Priority | Phase |
|---|---|---|---|---|---|---|
| BR-F-701 | Run SAST (Semgrep + CodeQL), dependency scan, secret scan, license scan, SBOM generation on every PR | Platform CI + Security Reviewer agent | Every PR | All scans complete; report attached | Must | 1 |
| BR-F-702 | Triage findings against context (real vs. false positive), map to OWASP / compliance frameworks | Security Reviewer agent | After scan completion | Triage report attached; mapping present | Must | 1 |
| BR-F-703 | Block PR merge on critical findings; permit high findings only with named DevSecOps exception | DevSecOps + Platform CI | Findings present | CI gate enforces; exceptions logged | Must | 1 |
| BR-F-704 | Run prompt-injection probes on features handling user-supplied content | Security Reviewer agent | Feature touches user input handling | Probe results recorded | Must | 2 |
| BR-F-705 | Tag AI-generated code with provenance metadata sufficient for license audit | Implementer agent + Platform | Code generation | Provenance present in commit metadata and SBOM | Must | 1 |

### 7.8 Code Review (BR-F-800s)

| ID | Statement | Actor | Trigger | Acceptance Criterion | Priority | Phase |
|---|---|---|---|---|---|---|
| BR-F-801 | Independent Code Reviewer agent (separate prompt and ideally different model from Implementer) reviews every PR | Code Reviewer agent | PR opened | Review comment present from reviewer agent | Must | 1 |
| BR-F-802 | Prohibit the same agent invocation from both implementing and reviewing the same PR | Platform | PR review routing | Audit log shows distinct agent invocations | Must | 1 |
| BR-F-803 | Require human Senior Engineer approval before merge | Senior Engineer | Pre-merge | Human approval recorded; CI enforces | Must | 1 |
| BR-F-804 | Reviewer must validate: correctness, conventions, security, performance, test adequacy | Code Reviewer agent | During review | Review output covers all five dimensions | Must | 1 |

### 7.9 Documentation (BR-F-900s)

| ID | Statement | Actor | Trigger | Acceptance Criterion | Priority | Phase |
|---|---|---|---|---|---|---|
| BR-F-901 | Update README, ADRs, API docs (OpenAPI), runbook entries, change log alongside code changes | Doc Writer agent | Every PR | Docs updated in same PR; CI blocks merge if public API changes without docs | Must | 1 |
| BR-F-902 | Doc Writer agent uses Haiku/Sonnet tier (cost-optimized) by default | Doc Writer agent | Doc generation | Model selection logged | Should | 1 |
| BR-F-903 | Architect spot-checks ADRs; TM approves customer-facing docs | Principal Architect + TM | New ADR / customer-facing doc | Approval recorded | Must | 1 |

### 7.10 Observability & Release (BR-F-1000s)

| ID | Statement | Actor | Trigger | Acceptance Criterion | Priority | Phase |
|---|---|---|---|---|---|---|
| BR-F-1001 | Instrument new code paths with structured logs, metrics, traces; generate dashboards and alert rules linked to runbooks | Observability Wirer agent | New code path | Telemetry and dashboard present; alert rule linked to runbook | Must | 2 |
| BR-F-1002 | Require SRE/DevSecOps review of alert thresholds and runbooks | DevSecOps | New alert | Approval recorded | Must | 2 |
| BR-F-1003 | Require human approval for production deploys; permit automated lower-env deploys | DevSecOps | Deploy event | Prod approval gate enforced | Must | 1 |
| BR-F-1004 | Generate release notes per release | Doc Writer agent | Release tag | Notes published | Should | 2 |
| BR-F-1005 | Document rollback plan for every production change | Observability Wirer agent + DevSecOps | Pre-prod-deploy | Plan present in release artifact | Must | 1 |

### 7.11 Operations Triage (BR-F-1100s)

| ID | Statement | Actor | Trigger | Acceptance Criterion | Priority | Phase |
|---|---|---|---|---|---|---|
| BR-F-1101 | Triage incoming alerts, correlate with recent changes, propose fix or escalate, draft incident timeline | Ops Triage agent | Alert fires | Triage output and recommendation logged | Should | 2 |
| BR-F-1102 | Prohibit autonomous write actions in production; agent proposes, human authorizes | Ops Triage agent + On-call | Any production-affecting action | Write actions require human authorization recorded | Must | 1 |
| BR-F-1103 | Auto-draft incident timeline for severity-2 and below; severity-1 handled by human-led timeline with agent assistance | Ops Triage agent + On-call | Incident declared | Timeline present and accurate | Should | 2 |

### 7.12 Cross-Cutting Capabilities (BR-F-1200s)

| ID | Statement | Actor | Trigger | Acceptance Criterion | Priority | Phase |
|---|---|---|---|---|---|---|
| BR-F-1201 | Maintain an approved-patterns library versioned in a dedicated repo, with patterns retrievable by agents. Initial coverage (Phase 1) must include reference architectures for: Java Spring Boot Microservices, .NET Enterprise APIs, React Frontend Standards, Python AI Services, Event-Driven Architecture, Agentic Workflow Architecture. Each pattern defines: folder structure, API conventions, logging standards, security standards, observability standards, testing standards, error-handling standards, naming standards. **Each pattern must additionally define provider-neutral abstraction interfaces** for the major vendor-dependent capabilities its applications will use — at minimum: AI/foundation model client, object storage, secrets, message bus, observability emitter, database access. Implementations for at least two providers per capability ship with the pattern | Principal Architect + Platform | Pattern added/modified | Library accessible by Architect/Scaffolder agents; versioned; ≥ 6 reference architectures present at Phase 1 exit with all eight defined elements per pattern; ≥ 2 provider implementations per vendor-dependent abstraction | Must | 1 |
| BR-F-1202 | Maintain engagement scaffold templates versioned in a dedicated repo, with templates retrievable by Scaffolder. Templates instantiate the vendor-neutral abstractions defined in BR-F-1201; the concrete provider is configured at scaffold time from the spec, not hard-coded; at least one alternate-provider configuration is included in the scaffold's CI matrix as a swap-test | Platform + Principal Architect | Template change | Templates accessible; engagement records template version; alternate-provider CI swap-test green on empty scaffold | Must | 1 |
| BR-F-1203 | Operate an evaluation harness with five layers: unit, task, integration, production, red-team | Platform | Every agent change | Eval runs in CI; results stored | Must | 1 |
| BR-F-1204 | Maintain golden task suites per agent, versioned with the agent | Platform | Agent change | Golden suite exists; passing threshold defined | Must | 1 |
| BR-F-1205 | Enforce a regression policy blocking prompt/model changes that drop golden-set score above defined threshold | Platform | Agent PR | Policy enforced in CI | Must | 1 |
| BR-F-1206 | Capture immutable audit log per agent invocation: tenant, agent, prompt hash, model + version, inputs (or hash), tool calls, outputs, human reviewer, decision | Platform | Every invocation | Log entries present, immutable, retained | Must | 1 |
| BR-F-1207 | Provide per-agent kill switch that disables the agent without redeploy | Platform + DevSecOps | Incident or governance need | Kill switch operational and tested | Must | 1 |
| BR-F-1208 | Maintain a one-page AI Risk Register reviewed quarterly | Security & Compliance | Quarterly cadence | Register present; review record maintained | Must | 1 |
| BR-F-1209 | Provide per-tenant isolation: separate repos, cloud accounts, secrets, vector stores, API keys | Platform + DevSecOps | New tenant onboarded | Isolation verified by control test | Must | 1 |
| BR-F-1210 | Operate a knowledge/context layer (RAG) over enterprise patterns and engagement history, scoped per tenant | Platform | Agent context retrieval | Retrieval scoped; cross-tenant leak controls verified | Must | 2 |
| BR-F-1211 | Maintain a versioned, reusable enterprise prompt template library covering: architecture generation, API generation, test generation, modernization analysis, security validation, documentation generation. Templates are building blocks composed into agent prompts; agent-level prompts reference template versions explicitly | Principal Architect + Platform Engineering | Template added/modified | Library accessible by all agent runtimes; each template versioned and referenced from at least one agent prompt; ≥ 6 categories populated at Phase 1 exit | Must | 1 |
| BR-F-1212 | Operate a vector store and prompt/context-storage strategy with: per-tenant index isolation, documented embedding model selection, retention policy aligned with data classification (§10.1), and lineage from retrieved chunk back to source document | Platform Engineering + DevSecOps | RAG retrieval, prompt assembly | Per-tenant indexes provisioned; cross-tenant retrieval test fails as expected; chunk-to-source lineage queryable | Must | 2 |
| BR-F-1213 | Enforce a documented governance area set covering: approved libraries, security policies, API conventions, naming standards, logging standards, error-handling standards, infrastructure policies, AI prompt governance. Each area has a named owner, a versioned policy document, and a CI-enforceable check where mechanizable | Principal Architect + DevSecOps | Governance changes | Each governance area has an owner, current policy version, and a measurable enforcement mechanism | Must | 1 |

### 7.13 Autonomy Matrix (Consolidated)

Consolidated, single-page view of which activities the platform performs autonomously, which require partial human approval, and which require explicit human approval. Derived from the functional requirements above; this table is a navigation aid, not a new requirement.

| Activity | Autonomy Level | Required Approver / Gate | Reference |
|---|---|---|---|
| Spec parsing from BRD / user stories | Autonomous | TM + client PO sign-off on resulting spec | BR-F-101 to 105 |
| Architecture candidate generation | Autonomous | — (advisory) | BR-F-201 |
| Architecture decision selection (signed ADR) | Human Approval Required | Principal Architect | BR-F-202 |
| Deviation from approved-patterns library | Human Approval Required | Principal Architect (named exception) | BR-F-203 |
| Repository scaffolding & baseline CI/CD/IaC | Autonomous | Senior Engineer reviews scaffold PR | BR-F-301 to 306 |
| Feature planning (low complexity) | Autonomous | — | BR-F-404 |
| Feature planning (high complexity / cross-cutting) | Human Approval Required | TM / Principal Architect | BR-F-403 |
| Feature implementation (code production) | Autonomous | — (gated downstream by review) | BR-F-501 to 506 |
| Adding a new dependency outside the approved-libraries list | Human Approval Required | DevSecOps | BR-F-505 |
| Test generation (unit, integration, contract, E2E) | Autonomous | QE Lead reviews for T3+T4 stories | BR-F-601 to 605 |
| Mutation-testing analysis | Autonomous | — | BR-F-602 |
| Security scan execution (SAST, deps, secrets, license) | Autonomous | — | BR-F-701 |
| Block on critical security finding | Autonomous block | — (no override mechanism) | BR-F-703 |
| Exception for high security finding | Human Approval Required | DevSecOps (named exception) | BR-F-703 |
| AI code review (advisory) | Autonomous | — | BR-F-801 |
| Code merge to main | Human Approval Required | Senior Engineer + green CI | BR-F-803 |
| Documentation generation (README, ADR, API docs, runbooks) | Autonomous | Architect spot-checks ADRs; TM approves customer-facing | BR-F-901 to 903 |
| Observability instrumentation & dashboard generation | Autonomous | DevSecOps reviews alert thresholds | BR-F-1001, 1002 |
| Lower-environment deployment | Autonomous | — | BR-F-1003 |
| Production deployment | Human Approval Required | DevSecOps | BR-F-1003 |
| Database schema migration | Human Approval Required | Senior Engineer + DevSecOps | Operating Principle 4 |
| Operations triage (alert analysis, recommendation) | Autonomous | — | BR-F-1101 |
| Production write actions during incident response | Human Approval Required | On-call engineer (per-action authorization) | BR-F-1102 |
| Severity-1 incident timeline | Partial Approval | Agent drafts; on-call leads and approves | BR-F-1103 |
| Addition / change to approved-patterns library | Human Approval Required | Principal Architect | BR-F-1201 |
| Addition / change to scaffold templates | Human Approval Required | Platform Engineering + Principal Architect | BR-F-1202 |
| Agent prompt or model change | Human Approval Required | Principal Architect or designated agent reviewer; must include eval delta | BR-F-1205 |
| Prompt template library change | Human Approval Required | Principal Architect + Platform Engineering | BR-F-1211 |
| Governance area policy change | Human Approval Required | DevSecOps + Security & Compliance | BR-F-1213 |
| Per-agent kill switch operation | Human-only (operational) | DevSecOps | BR-F-1207 |
| Per-tenant data deletion / engagement closure | Human Approval Required | DevSecOps + Head of Delivery | BR-D-107 |

Three rules apply universally regardless of the table above:
1. **No autonomous production write actions, ever.** The agent may propose; only a human authorizes.
2. **Irreversible operations require explicit human approval at the time of the operation**, even if the operation is technically "autonomous" in this matrix (e.g., schema migration in a lower env may still require approval if it cannot be rolled back).
3. **Cross-tenant operations are prohibited regardless of autonomy level**, enforced by tenant isolation (BR-F-1209).

---

## 8. Non-Functional Requirements

ID scheme: `BR-NF-XXX`. Every NFR has a measurable target.

### 8.1 Security & Compliance

| ID | Statement | Target | Phase |
|---|---|---|---|
| BR-NF-101 | Tenant data isolation: no cross-tenant access via models, vector stores, logs | 100% verified by quarterly control test; zero confirmed violations | 1 |
| BR-NF-102 | Foundation model provider posture: Zero Data Retention (ZDR) or equivalent enterprise terms | 100% of model usage; no exceptions | 1 |
| BR-NF-103 | Prompt-injection defense: red-team eval suite covers OWASP LLM Top 10 categories | All categories represented; pass rate ≥ 95% | 2 |
| BR-NF-104 | License/IP compliance on generated code: incompatible licenses blocked at PR | 0 incompatible licenses in merged code | 1 |
| BR-NF-105 | Audit log retention | Per-client policy, default 7 years; immutable; replayable | 1 |
| BR-NF-106 | SOC 2 Type II readiness | Achieve readiness by end Phase 2; audit by Phase 3 | 2 |
| BR-NF-107 | ISO 27001 alignment | Control mapping complete by end Phase 2 | 2 |
| BR-NF-108 | HIPAA-compatible deployment option | Available for tier-1 healthcare engagements by end Phase 2 | 2 |
| BR-NF-109 | GDPR data flow documentation | Complete for every tenant from Phase 1 | 1 |
| BR-NF-110 | EU AI Act risk classification per agent and per engagement | Classification recorded; high-risk agents gated to Phase 3 review | 2 |

### 8.2 Performance

| ID | Statement | Target | Phase |
|---|---|---|---|
| BR-NF-201 | Intake Analyst end-to-end latency for a 50-page BRD | ≤ 5 minutes p95 | 1 |
| BR-NF-202 | Architect agent latency to produce 3 candidate architectures | ≤ 10 minutes p95 | 1 |
| BR-NF-203 | Scaffolder end-to-end (empty scaffold → green CI) | ≤ 30 minutes p95 | 1 |
| BR-NF-204 | Implementer agent to first PR for a small story | ≤ 20 minutes p95 | 1 |
| BR-NF-205 | Code Reviewer agent latency on a 500-LOC PR | ≤ 3 minutes p95 | 1 |
| BR-NF-206 | Security Reviewer triage latency on standard scan output | ≤ 5 minutes p95 | 1 |

### 8.3 Availability

| ID | Statement | Target | Phase |
|---|---|---|---|
| BR-NF-301 | Platform control plane availability | 99.5% Phase 1, 99.9% Phase 2 | 1 |
| BR-NF-302 | Graceful degradation when primary model provider unavailable: fall back to secondary or queue with notification | Tested via failover drill quarterly | 2 |

### 8.4 Scalability

| ID | Statement | Target | Phase |
|---|---|---|---|
| BR-NF-401 | Concurrent active engagements supported | 5 Phase 1, 25 Phase 2, 100 Phase 3 | 1 |
| BR-NF-402 | Concurrent agent invocations supported | 50 Phase 1, 250 Phase 2 | 1 |

### 8.5 Cost & Unit Economics

| ID | Statement | Target | Phase |
|---|---|---|---|
| BR-NF-501 | Prompt caching enabled where applicable for repeated context | Cache hit rate ≥ 60% on long-context agents | 1 |
| BR-NF-502 | Per-engagement token budget tracking and alerting | Alerts at 80%/100% of forecast | 1 |
| BR-NF-503 | Model tiering enforced: Haiku/Sonnet by default, Opus only for designated agents/tasks | Spend mix matches tier policy ± 10% | 1 |

### 8.6 Auditability & Traceability

| ID | Statement | Target | Phase |
|---|---|---|---|
| BR-NF-601 | Every artifact (file, PR, commit, ADR, doc) traceable to agent + prompt version + model version | 100% coverage | 1 |
| BR-NF-602 | Audit log immutability | Append-only store; tamper-evident | 1 |
| BR-NF-603 | Replayability: any past agent invocation can be replayed with the same inputs | Spot-check 5% sample monthly; ≥ 95% replayable | 2 |

### 8.7 Portability

These NFRs distinguish between (a) the platform itself and (b) the applications generated by the platform. Both must be portable; the latter is a contractual promise to clients.

| ID | Statement | Target | Phase |
|---|---|---|---|
| BR-NF-701 | **Platform** multi-provider posture: ability to route to alternate model provider for resilience | Verified via failover test by end Phase 2 | 2 |
| BR-NF-702 | **Platform** cloud-portable deployment: platform deployable to AWS, Azure, GCP per client need | Two of three available by end Phase 2 | 2 |
| BR-NF-703 | **Generated applications** are vendor-agnostic by default for cloud provider, AI/foundation model provider, database engine, message bus, object storage, and observability backend. Any vendor-specific dependency requires named exception per BR-F-208 | 100% of new engagements at Phase 1 exit conform; exception rate measured per quarter | 1 |
| BR-NF-704 | **AI/foundation model provider portability** in generated applications: model client behind a provider-neutral interface; swap from one provider to another achievable via configuration change (no business-logic edits) | Swap verified at scaffold time and by quarterly engagement audit; swap configuration takes ≤ 1 hour engineer time | 1 |
| BR-NF-705 | **Generated application portability validation**: each pattern's CI matrix includes a periodic alternate-provider swap test that exercises core functionality against a second provider configuration | Swap test green on every released pattern version | 2 |

### 8.8 Data Residency

| ID | Statement | Target | Phase |
|---|---|---|---|
| BR-NF-801 | Per-tenant data residency configurable to client requirement (EU, US, India, etc.) | Available from Phase 1 for top three regions | 1 |

---

## 9. External Interfaces & Integrations

ID scheme: `BR-I-XXX`.

| ID | Interface | Purpose | Phase | Notes |
|---|---|---|---|---|
| BR-I-101 | Anthropic API (Claude Opus / Sonnet / Haiku) | Primary foundation model provider | 1 | Enterprise agreement with ZDR required |
| BR-I-102 | Claude Agent SDK | Agent runtime / tool-use loop | 1 | Extend with custom subagents and skills |
| BR-I-103 | Secondary model provider (TBD) | Failover and multi-provider posture | 2 | Selection by end Phase 1 |
| BR-I-104 | GitHub / GitLab | Source control hosting (per client) | 1 | Both supported |
| BR-I-105 | Jira / Linear / Azure DevOps Boards | Ticketing | 1 | Pluggable adapter |
| BR-I-106 | GitHub Actions / Jenkins / GitLab CI / Azure DevOps Pipelines | CI/CD execution | 1 | Pluggable adapter |
| BR-I-107 | Terraform / Terraform Cloud (default); Bicep (Azure-targeted engagements) | IaC | 1 | Module library is Opteamix IP; Bicep support gated to engagements where the client mandates Azure-native tooling |
| BR-I-108 | Datadog / Grafana / Splunk / Dynatrace | Observability (per client) | 1 | Pluggable adapter |
| BR-I-109 | Semgrep + CodeQL | SAST | 1 | Both, complementary coverage |
| BR-I-110 | Snyk / OSV | Dependency scanning | 1 | One required |
| BR-I-111 | gitleaks / TruffleHog | Secret scanning | 1 | One required |
| BR-I-112 | FOSSA / ScanCode | License scanning | 1 | One required |
| BR-I-113 | `inspect-ai` | Eval harness base | 1 | Extend with golden-task runners |
| BR-I-114 | Enterprise SSO/IDP (Okta, Entra ID, etc.) | Authentication and authorization | 1 | SAML/OIDC |
| BR-I-115 | Secrets vault (HashiCorp Vault, AWS Secrets Manager) | Secrets management | 1 | Pluggable adapter |
| BR-I-116 | Per-tenant cloud accounts (AWS / Azure / GCP) | Tenant isolation | 1 | One account/subscription/project per engagement |
| BR-I-117 | Slack / Teams | Operational notifications | 1 | Pluggable adapter |
| BR-I-118 | SonarQube (or equivalent: SonarCloud, Codacy) | Code-quality gate in CI | 1 | One required; integrated into Scaffolder CI baseline |
| BR-I-119 | Vector store (selection TBD by Phase 1 end: candidates include Pinecone, Weaviate, pgvector, OpenSearch) | Per-tenant context/RAG index | 2 | Per-tenant isolation mandatory; encryption at rest required |

---

## 10. Data Requirements

ID scheme: `BR-D-XXX`.

### 10.1 Data Classification Tiers

| Tier | Definition | Examples | Handling |
|---|---|---|---|
| **T1 — Public** | Information publicly available | Open-source code, public documentation | No restrictions |
| **T2 — Internal** | Opteamix internal but non-sensitive | Internal patterns library, scaffold templates | No external sharing without approval |
| **T3 — Confidential** | Client business data, non-regulated | BRDs, requirements, non-PII engagement content | Tenant-isolated; ZDR with provider; per-client retention |
| **T4 — Restricted** | Regulated, PII, PHI, financial, secrets | Production data samples, credentials, PHI | On-prem or in-region deployment; encryption at rest and in transit; need-to-know access; never sent to model providers without explicit per-record approval |

### 10.2 Data Requirements

| ID | Statement | Phase |
|---|---|---|
| BR-D-101 | Tag every artifact and prompt input with classification tier | 1 |
| BR-D-102 | Prohibit T4 data from being included in prompts unless approved redaction or in-tenant model path | 1 |
| BR-D-103 | Audit log schema: timestamp, tenant_id, engagement_id, agent_id, agent_version, prompt_hash, model_id, model_version, input_hash, output_hash, tool_calls[], human_reviewer_id, decision, classification_tier | 1 |
| BR-D-104 | PII handling: detect and flag PII in prompts; redact or route to in-tenant model where required | 2 |
| BR-D-105 | IP/license tagging on every commit of AI-generated code | 1 |
| BR-D-106 | Per-tenant retention policy: default 7 years for audit logs, configurable down to client requirement | 1 |
| BR-D-107 | Right-to-delete: capability to purge a tenant's data on engagement closure within client-agreed SLA | 2 |

---

## 11. Constraints & Assumptions

### Constraints
- C1: Foundation model availability and pricing are external dependencies; the platform must operate within commercial terms of the provider agreement.
- C2: Client-mandated tooling overrides platform default choices (e.g., a client requiring Jenkins displaces GitHub Actions).
- C3: Regulatory landscape (especially EU AI Act, sectoral regulation) may force scope or design changes during build.
- C4: Talent availability for the Platform Engineering team is a constraint; recruiting AI-fluent platform engineers is a known supply gap.
- C5: Client willingness to accept AI-generated artifacts varies; some engagements may require human-only fallback paths.

### Assumptions
- A1: Anthropic enterprise terms (ZDR, BAA where required) are obtainable on commercially acceptable terms.
- A2: Opteamix leadership commits sustained funding through Phase 3 (~18 months).
- A3: Existing approved-patterns and scaffold templates can be assembled from current engagement IP within Phase 1.
- A4: L&D function can stand up the training curriculum on the timeline described in the Training Guide.
- A5: Client contracts can be amended to permit platform use within existing engagement structures.

---

## 12. Dependencies

| Dependency | Owner | Phase Required By |
|---|---|---|
| Anthropic enterprise agreement (ZDR + appropriate terms) | Legal + Finance | Phase 1 kickoff |
| Approved-patterns library v0 (initial 10 patterns) | Principal Architects | Phase 1 mid |
| Scaffold templates v0 (2–3 engagement archetypes) | Platform Engineering + Principal Architects | Phase 1 mid |
| Eval harness v0 with golden tasks for top 5 agents | Platform Engineering | Phase 1 exit |
| AI Risk Register v1.0 approved | Security & Compliance | Phase 1 mid |
| Per-tenant cloud account provisioning automation | DevSecOps + Platform Engineering | Phase 1 exit |
| Training curriculum v1.0 piloted with cohort 1 | L&D + Practice Heads | Phase 1 exit |
| Legal review of IP/licensing for AI-generated code | Legal | Phase 1 mid |
| Client engagement selected for proving engagement | Head of Delivery + CTO | Phase 1 mid |

---

## 13. Risks & Mitigations

| # | Risk | Likelihood | Impact | Mitigation | Owner |
|---|---|---|---|---|---|
| R1 | Model provider regression causes silent quality drop | M | H | Continuous golden-task evals; regression policy blocks shipping; multi-provider failover | Platform Eng |
| R2 | Prompt injection on a real engagement | M | H | Treat all repo/BRD content as untrusted; red-team eval set; least-privilege tools; kill switch | DevSecOps |
| R3 | IP/licensing contamination in generated code | M | H | License scanning gate; provider terms with training-data assurances; provenance tagging | Legal + DevSecOps |
| R4 | Agent hallucinates an architecture that ignores a known constraint | M | M | Constraints checklist; Principal Architect mandatory review; ADR sign-off | Principal Architects |
| R5 | Client refuses AI-generated artifacts mid-engagement | L | H | Pre-engagement client conversation; contract amendments; human-only fallback path | Head of Delivery |
| R6 | Cost overrun on model spend | M | M | Token budget tracking + alerts; model tiering; prompt caching | Finance + Platform Eng |
| R7 | Talent gap: insufficient platform engineers | M | H | Train-the-trainer; targeted hiring; external partnership; reduce Phase 2 scope if needed | Head of Platform Eng |
| R8 | Audit failure during client security review | L | H | Audit log immutability; quarterly internal audit; SOC 2 readiness | Security & Compliance |
| R9 | Provider lock-in restricts negotiation | M | M | Multi-provider posture from Phase 2; abstraction layer over SDK; portable model contracts | Platform Eng |
| R10 | Regulatory shift (EU AI Act or sectoral) invalidates a capability | L | H | Quarterly regulatory review; conservative high-risk agent posture; modular design enabling capability disablement | Security & Compliance |

---

## 14. Phased Delivery & Milestones

### Phase 1 — Foundation (0–90 days)
**Entry criteria:** Anthropic agreement in place, platform team named, AI Risk Register v0 drafted, Legal sign-off on generated-code IP posture.

**Deliverables:**
- Approved-patterns library v0 (≥ 10 patterns).
- Scaffold templates v0 (≥ 2 engagement archetypes).
- Five agents operational with evals: Intake Analyst, Architect, Scaffolder, Implementer, Code Reviewer.
- Eval harness v0 (inspect-ai-based).
- Audit log infrastructure operational with replayability spot-checks passing.
- Per-tenant isolation pattern validated.
- AI Risk Register v1.0 approved.
- Training curriculum v1.0 launched with first cohort (foundational track + Principal Architect / DevSecOps tracks).
- Proving engagement scoped, kickoff completed, baseline KPIs measured.

**Exit criteria:** All Must-priority Phase 1 functional and non-functional requirements met; proving engagement at midpoint review with KPIs trending to targets; no open critical risks.

### Phase 2 — Orchestration (3–6 months)
**Entry criteria:** Phase 1 exit met; proving engagement complete with passing KPIs (or kill-criteria adjustment); leadership re-approval.

**Deliverables:**
- Remaining agents operational: Feature Planner, Test Generator, Security Reviewer, Doc Writer, Observability Wirer, Ops Triage.
- Knowledge/context (RAG) layer in production.
- Multi-provider failover capability.
- Cloud-portable deployment to second cloud.
- SOC 2 Type II readiness achieved.
- ISO 27001 control mapping complete.
- Training rollout: 60% of delivery workforce at Practitioner or higher.
- Three additional engagements onboarded.

**Exit criteria:** Phase 2 KPI targets met; SOC 2 readiness achieved; ≥ 3 concurrent engagements running successfully.

### Phase 3 — Autonomy Expansion (6–18 months)
**Entry criteria:** Phase 2 exit met; CTO and board re-approval; budget renewed.

**Deliverables:**
- Self-healing pipeline capability for non-production environments.
- Optimization agents for performance and cost.
- Predictive delivery analytics.
- Enterprise memory layer across tenants (subject to legal/IP review).
- Platform supports 100 concurrent engagements.
- Training rollout: 85% certification; Lead-tier population established.

**Exit criteria:** Phase 3 KPI targets met; platform self-sustaining operationally; clear roadmap to Phase 4 (commercial expansion to outcome-priced engagements).

---

## 15. Acceptance Criteria

Per-capability acceptance gates. All must be true for the capability to be considered delivered.

### Intake & Spec
- A1: `spec.yaml` schema v1 published and enforced in CI.
- A2: 5 sample BRDs processed end-to-end with QE Lead validation of output quality.

### Architecture Decision
- A3: ≥ 10 approved patterns in the library with example ADRs.
- A4: Sample engagement walks through Architect agent → Principal Architect approval → signed ADR.

### Project Scaffolding
- A5: 2 scaffold templates operational; both produce a green-CI repo within BR-NF-203 latency.

### Feature Implementation & Code Review
- A6: ≥ 10 sample stories implemented end-to-end with green CI, AI review, human approval.
- A7: First-pass acceptance rate measured at ≥ 55% on the proving engagement.

### Test Generation
- A8: Mutation score ≥ 60% on the proving engagement's AI-generated tests.

### Security Review
- A9: Zero critical findings in merged code on the proving engagement.
- A10: Red-team prompt-injection eval suite operational with documented pass rates.

### Documentation
- A11: 100% of merged PRs that change public APIs include updated OpenAPI docs.

### Observability & Release
- A12: Every new alert in the proving engagement has a runbook entry linked.

### Operations Triage
- A13: 50% of severity-3/4 alerts in the proving engagement triaged by Ops Triage agent within 5 minutes.

### Cross-cutting
- A14: 100% of artifacts in the proving engagement traceable to agent + prompt version + model version.
- A15: Per-tenant isolation verified by quarterly control test.
- A16: AI Risk Register reviewed quarterly with documented updates.

---

## 16. Glossary

| Term | Definition |
|---|---|
| **Actor Model** | The defined responsibilities of AI agents and human roles across the eleven SDLC stages |
| **ADR** | Architecture Decision Record |
| **Agent** | A scoped AI system with a defined responsibility, prompt, model, and tool set |
| **Approved-Patterns Library** | Versioned repository of Opteamix-blessed architecture and design patterns |
| **BRD** | Business Requirements Document |
| **Eval / Evaluation** | A test of an agent's output against a golden reference or rubric |
| **Golden Task** | A frozen input-and-expected-output pair used as a regression test for an agent |
| **Implementer Agent** | The AI agent responsible for writing feature code |
| **Kill Switch** | A platform-level control that disables a specific agent without redeploy |
| **Mutation Score** | The percentage of mutants killed by a test suite — a measure of test strength |
| **NFR Tier** | Non-functional requirement severity classification |
| **Proving Engagement** | The pilot engagement that exercises all 11 stages end-to-end |
| **RAG** | Retrieval-Augmented Generation; pulling relevant context into a prompt |
| **Scaffold Template** | A versioned engagement starting-point including repo, CI/CD, IaC, observability, security baselines |
| **Security Tier** | Classification from T1 (public) to T4 (restricted) governing data handling |
| **SBOM** | Software Bill of Materials |
| **Tenant** | An isolated environment for one client engagement |
| **Vendor-Agnostic / Vendor-Neutral** | Property of generated applications such that the application's business logic does not depend on a specific cloud provider, AI/foundation model provider, database engine, message bus, object storage, or observability backend; vendor choice is configured behind abstraction interfaces and swappable without rewriting business logic. Applies most stringently to AI/foundation model providers (BR-F-207, BR-NF-704) |
| **ZDR** | Zero Data Retention; a provider posture in which prompts/outputs are not retained |

---

## 17. Approval & Sign-Off

| Role | Name | Signature | Date |
|---|---|---|---|
| Chief Technology Officer | _________________________ | _________________________ | __________ |
| Head of Platform Engineering | _________________________ | _________________________ | __________ |
| Head of Engineering | _________________________ | _________________________ | __________ |
| Head of Security & Compliance | _________________________ | _________________________ | __________ |
| Head of Delivery / PMO | _________________________ | _________________________ | __________ |
| Head of Finance | _________________________ | _________________________ | __________ |
| Head of L&D | _________________________ | _________________________ | __________ |
| Legal | _________________________ | _________________________ | __________ |

---

## Appendix A — Mapping of Functional Requirements to Actor Model Stages

| Actor Model Stage | Primary AI Actor | Primary Human Gate | Functional Requirements |
|---|---|---|---|
| 1. Intake & Intent Capture | Intake Analyst | TM + Client PO | BR-F-101 to BR-F-105 |
| 2. Architecture Decision | Architect | Principal Architect | BR-F-201 to BR-F-205 |
| 3. Project Structure & Scaffolding | Scaffolder | Senior Engineer | BR-F-301 to BR-F-306 |
| 4. Feature Planning | Feature Planner | TM / Principal Architect (high-complexity) | BR-F-401 to BR-F-404 |
| 5. Feature Implementation | Implementer | Code Review (next stage) | BR-F-501 to BR-F-506 |
| 6. Test Generation | Test Generator | QE Lead | BR-F-601 to BR-F-605 |
| 7. Security Check | Security Reviewer | DevSecOps | BR-F-701 to BR-F-705 |
| 8. Code Review | Code Reviewer | Senior Engineer | BR-F-801 to BR-F-804 |
| 9. Documentation | Doc Writer | Architect / TM | BR-F-901 to BR-F-903 |
| 10. Observability & Release | Observability Wirer | DevSecOps | BR-F-1001 to BR-F-1005 |
| 11. Operations Triage | Ops Triage | On-call Engineer | BR-F-1101 to BR-F-1103 |
| Cross-cutting | Platform | Principal Architect + DevSecOps + Sec & Compliance | BR-F-1201 to BR-F-1210 |

---

*End of Business Requirements Document.*
