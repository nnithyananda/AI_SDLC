---
title: "AI-Orchestrated SDLC Platform — Architecture Diagrams"
type: design
status: draft
tags: [design, architecture, diagram]
updated: 2026-06-26
---

# AI-Orchestrated SDLC Platform — Architecture

These diagrams render the hand-drawn **AI SDLC + TLC** sketch as formal Mermaid
diagrams, grounded in [[spine-checkpoint-1-architecture]] and the
[TSD](../../AI_Orchestrated_SDLC_Platform_TSD.md).

- **Diagram 1** — the SDLC + TLC delivery pipeline (the hand sketch, left→right flow).
- **Diagram 2** — the platform architecture (the three planes + per-tenant layer from TSD §4).
- **Diagram 3** — the spine end-to-end thread (one engagement, runtime sequence).
- **Diagram 4** — data classification & handling (T1–T4 routing + provider boundary).

**Rendered exports** (PNG + SVG) live in [`diagrams/`](diagrams/), regenerated with:

```powershell
python diagrams/extract_mermaid.py architecture-diagram.md diagrams
# then for each diagrams/*.mmd:
docker run --rm -v "${PWD}:/data" minlag/mermaid-cli -i /data/diagrams/<name>.mmd -o /data/diagrams/<name>.png -b white -s 2
```

---

## 1. AIDLC & TLC Automation Platform

> The platform splits into two halves. The **Opteamix Registry** (left) is the shared
> knowledge base — approved tech stacks, project templates, pre-built connectors,
> prior deliveries — managed by an Admin/Maintainer and surfaced through an **LLM +
> Vector DB**. The **Automation Flow** (right) is the per-engagement pipeline,
> wrapped by the **AI SDLC + TLC orchestration layer**: a **BRD** enters, a **New
> Project** is started (seeded by a matched **Base Project** precedent), clarified
> through a non-blocking conversational gate, then driven through TSD → tech-stack /
> connector selection → project & codebase initialization, and finally handed to the
> **TLC** maintenance loop. The registry feeds every stage; finished work feeds back
> to re-index the Vector DB.

```mermaid
flowchart LR
    BRD([BRD Input]):::input

    subgraph ORCH["AI SDLC + TLC · orchestration layer"]
        direction TB
        NEW["New / Base Project<br/><i>new build seeded by matched precedent</i>"]:::stage
        QA["Conversational Q&A + Architecture Convo<br/><i>no-code · no-lock — non-blocking elicitation</i>"]:::stage
        TSD["TSD<br/><i>technical spec · auto-generated</i>"]:::stage
        TECH["Tech Stack<br/><i>library/DB + connector selection</i>"]:::stage
        CONN["Connector<br/><i>git · postgres · azure · rabbitmq …</i>"]:::stage
        PINIT["Project Initializer<br/><i>workspace init · dependency resolution</i>"]:::stage
        CINIT["Codebase Initializer<br/><i>scaffold · structure generation</i>"]:::stage
        NEW --> QA --> TSD --> TECH --> CONN --> PINIT --> CINIT
    end

    TLC["Admin / Maintain<br/><b>(TLC — Total Life Cycle)</b><br/>ops triage · evolve · re-scaffold"]:::maintain

    BRD --> NEW
    CINIT --> TLC
    TLC -.->|change requests| BRD

    %% non-blocking feedback loops
    QA -.->|feedback| NEW
    TSD -.->|feedback| QA

    subgraph REG["Opteamix Registry · platform knowledge base"]
        direction TB
        STACKS["✓ Approved Tech Stacks<br/>.NET 10/C# · ASP.NET Core · MassTransit · Azure Functions<br/>React/TS · Node/Express · Natural/ADABAS · z/OS<br/>PostgreSQL · Redis/RabbitMQ · ADABAS/DB2 · Azure SQL"]:::reg
        TMPL["◇ Project Templates<br/>Microservice · CQRS/event-sourced · Batch/ETL · Mainframe<br/>API gateway · Event-driven SaaS · TOGAF · NES domain<br/>BRD→TSD · Architecture canvas · Sprint plan · Audit trail"]:::reg
        CONNS["⬡ Pre-built Connectors<br/>GitHub/GitLab · Azure DevOps · Jira · Bitbucket<br/>PostgreSQL · Redis · RabbitMQ/SB · ADABAS/DB2<br/>npm/NuGet · SonarQube · Dynatrace · Claude AI API"]:::reg
        BASE["Base Project precedent<br/><i>prior delivery matching requirements</i>"]:::base
        LLM["LLM · Claude Opus/Sonnet/Haiku"]:::llm
        VDB[("Vector DB<br/>tech-stack patterns · Claude setup<br/>prompt library · prior deliveries")]:::llm
        VDB --> BASE
        VDB --- LLM
    end

    ADMIN["Admin / Maintainer<br/><i>registry config & maintenance</i>"]:::admin
    ADMIN -.->|manages| REG

    %% registry → flow feeds (clean, one purpose per edge)
    TMPL -->|template| TSD
    STACKS -->|approved| TECH
    CONNS -->|provides| CONN
    BASE ==>|reference architecture / ADRs| QA
    BASE -.->|matched to BRD| NEW
    LLM -. AI model context .-> QA
    CINIT -. re-index / feedback .-> VDB

    classDef input fill:#1f6feb,color:#fff,stroke:#0b3d91,stroke-width:1px;
    classDef stage fill:#e8f0fe,color:#11213a,stroke:#1f6feb,stroke-width:1px;
    classDef maintain fill:#fff3cd,color:#3a2f11,stroke:#b8860b,stroke-width:1px;
    classDef reg fill:#e6ffed,color:#0b2e13,stroke:#2da44e,stroke-width:1px;
    classDef base fill:#f3e6ff,color:#2a0b3a,stroke:#8250df,stroke-width:2px;
    classDef llm fill:#ede7ff,color:#241257,stroke:#6f42c1,stroke-width:1px;
    classDef admin fill:#f6f8fa,color:#222,stroke:#888,stroke-width:1px;
```

> **New vs Base Project.** A *New Project* is the build initiated from the incoming
> BRD. A *Base Project* is a previously delivered Opteamix engagement whose
> architecture/requirements are close to the new ones; it is indexed in the Vector
> DB and surfaced as **precedent** (reference architecture, ADRs, reusable patterns)
> to seed and de-risk the new build rather than starting from a blank page.
>
> **Gate label (placeholder):** I've written the elicitation gate as *"no-code ·
> no-lock — non-blocking"*. Tell me the exact wording you want and I'll swap it in
> one edit.

**Stage → agent → output mapping** (TSD §7.4):

| Pipeline stage | Owning agent | Output artifact | Backing store |
|---|---|---|---|
| New / Base Project | Tenant Provisioning + Architect (precedent via RAG) | engagement repo + matched prior delivery | Gitea/GitHub, Vault, Postgres, Vector DB |
| Conversational Q&A + Architecture | Intake Analyst → Architect | clarified reqs + ADR (vendor-neutral) | engagement repo |
| TSD | Architect | technical spec | engagement repo |
| Tech Stack | Architect / Scaffolder | selected stack + connectors | registry (approved stacks) |
| Connector | Scaffolder | wired CI/CD, IaC, DB, libs (PAL) | git, postgres, registry connectors |
| Project Initializer | Scaffolder | workspace + resolved dependencies | engagement repo |
| Codebase Initializer | Scaffolder / Implementer | scaffolded source + PRs | engagement repo |
| Admin / Maintain (TLC) | Ops Triage / Doc Writer | runbooks, fixes, re-scaffold | governance + repo |

---

## 2. Platform Architecture — Three Planes + Per-Tenant Layer

> Formalises TSD §4.1. The pipeline above runs *on top of* this. Everything left of
> the tenant boundary is **shared**; everything right is **isolated per engagement**.

```mermaid
flowchart TB
    subgraph CONTROL["CONTROL PLANE (shared)"]
        direction LR
        UI["Web UI / CLI"]:::svc
        API["Control API<br/><i>FastAPI</i>"]:::svc
        AUTH["Auth / RBAC<br/><i>Keycloak / OIDC</i>"]:::svc
        WF["Workflow / Orchestration<br/><i>Temporal</i>"]:::svc
    end

    subgraph AGENT["AGENT & KNOWLEDGE PLANE (shared) — the Opteamix Registry"]
        direction LR
        RT["Agent Runtime<br/><i>Claude Agent SDK · 11 agents</i>"]:::svc
        KNOW["Knowledge Layer<br/><i>patterns · scaffolds · prompts</i>"]:::svc
        RAG[("Vector Store / RAG<br/><i>pgvector · embeddings</i>")]:::store
        EVAL["Eval Harness<br/><i>inspect-ai</i>"]:::svc
    end

    subgraph GOV["GOVERNANCE PLANE (shared)"]
        direction LR
        AUDIT[("Audit Log<br/><i>hash-chain · Object Lock</i>")]:::store
        RISK["AI Risk Register"]:::svc
        KILL["Kill Switch"]:::svc
        APPR["Approval Workflows"]:::svc
    end

    subgraph TENANT["PER-TENANT LAYER (isolated per engagement)"]
        direction LR
        REPO[("Engagement Repo<br/><i>Gitea / GitHub</i>")]:::store
        CLOUD["Cloud Account"]:::svc
        SECRET[("Secrets Vault<br/><i>HashiCorp Vault ns</i>")]:::store
        TVEC[("Vector Index<br/><i>pgvector schema</i>")]:::store
        KEY["Anthropic API Key"]:::svc
    end

    EXT_AI["External:<br/>Anthropic API"]:::ext
    EXT_CLIENT["External:<br/>Client systems<br/>(CI/CD, observability)"]:::ext

    UI --> API
    API --> AUTH
    API --> WF
    WF --> RT
    RT --> KNOW
    KNOW --> RAG
    RT --> EVAL
    RT --> AUDIT
    WF --> APPR
    API --> KILL

    WF ==>|tenant_id scoped| TENANT
    RT -->|per-tenant key + egress allow-list| KEY
    KEY --> EXT_AI
    RT --> REPO
    REPO --> TVEC
    TENANT --> EXT_CLIENT

    classDef svc fill:#e8f0fe,color:#11213a,stroke:#1f6feb,stroke-width:1px;
    classDef store fill:#e6ffed,color:#0b2e13,stroke:#2da44e,stroke-width:1px;
    classDef ext fill:#f0f0f0,color:#222,stroke:#888,stroke-width:1px,stroke-dasharray:4 3;
```

**Isolation invariant:** `tenant_id` is threaded token → API → workflow → agent →
audit → repo namespace. Cross-tenant reads are blocked by construction (separate
schemas, connections, network policies) and proven by a CI isolation probe
([[tenant-isolation]], BR-NF-101 / A15).

---

## 3. Spine End-to-End Thread (one engagement)

> The runtime sequence from [[spine-checkpoint-1-architecture]] — what actually
> happens for a single "create engagement → spec → approve" thread.

```mermaid
sequenceDiagram
    autonumber
    actor TM as TM (human)
    participant API as Control API
    participant WF as Temporal Workflow
    participant V as Vault
    participant AG as Intake Analyst (Job)
    participant CL as Anthropic API
    participant GIT as Gitea (engagement repo)
    participant AUD as Audit Log (Object Lock)
    actor PA as Principal Architect

    TM->>API: POST /v1/engagements {name, tenant}
    API->>GIT: provision repo
    API->>WF: start EngagementSpineWorkflow → engagement_id
    TM->>API: POST /v1/engagements/{id}/intake
    API->>WF: signal intake
    WF->>V: issue tenant-scoped key
    WF->>AG: spawn Intake Analyst (scoped identity, egress allow-list)
    AG->>CL: real Claude call (read sample BRD)
    CL-->>AG: draft spec
    AG->>GIT: commit spec.yaml
    AG->>AUD: hash-chained audit record (blobs → Object Lock)
    WF-->>WF: state = AWAITING_APPROVAL (await "spec-approved")
    PA->>API: POST /v1/engagements/{id}/spec/approve
    API->>AUD: write approval record
    API->>WF: signal "spec-approved"
    WF-->>WF: engagement.status = spec-approved
    TM->>API: GET /v1/audit?engagement_id=... → full chain
```

Demonstrates **K7** (100% traceability), **BR-NF-101/602** (isolation + immutable
audit), and acceptance **A14/A15** on the skeleton.

---

## 4. Data Classification & Handling (T1–T4)

> Formalises TSD §8.3 and the data controls (BR-D-101..104, BR-NF-102). Every piece
> of content that enters the platform is classified at intake, then routed by tier.
> The hard rule: **T4 never crosses the model-provider boundary** without explicit
> per-record approval. Three enforcement points gate the flow — the intake
> classifier, the pre-prompt T4 redactor/blocker, and the vector-index ingestion
> filter.

```mermaid
flowchart TB
    IN([Incoming content<br/>BRD · code · docs · user input]):::input
    CLS{{"Static Classifier<br/><i>at intake (BR-D-101)</i>"}}:::gate

    IN --> CLS
    CLS -->|T1 Public| T1
    CLS -->|T2 Internal| T2
    CLS -->|T3 Confidential| T3
    CLS -->|T4 Restricted| T4

    subgraph TIERS["Classified content"]
        direction TB
        T1["T1 — Public"]:::t1
        T2["T2 — Internal"]:::t2
        T3["T3 — Confidential"]:::t3
        T4["T4 — Restricted"]:::t4
    end

    %% storage routing
    T1 --> CTRL[("Control + tenant stores")]:::store
    T2 --> CTRL
    T3 --> TEN[("Tenant store only")]:::store
    T4 --> TENK[("Tenant store only<br/>encrypt-at-rest<br/>per-tenant KMS CMK")]:::store

    %% vector index ingestion filter
    T1 --> VF{{"Vector-index<br/>ingestion filter<br/>(BR-F-1212)"}}:::gate
    T2 --> VF
    T3 --> VF
    T4 -. blocked unless override .-> VF
    VF --> VEC[("Per-tenant<br/>Vector Index")]:::store

    %% provider boundary
    RED{{"Pre-prompt redactor /<br/>T4 blocker (BR-D-104)"}}:::gate
    T1 --> RED
    T2 --> RED
    T3 --> RED
    T4 ==>|requires explicit<br/>per-record approval<br/>BR-D-102| RED

    RED -->|T1 freely| PROV
    RED -->|T2 with logging| PROV
    RED -->|T3 under ZDR · logged + hashed| PROV
    RED -.->|T4 DENY by default| STOP[["⛔ Not sent to provider"]]:::stop

    PROV["Anthropic API<br/><i>(model provider boundary)</i>"]:::ext
    PROV --> AUD[("Audit Log<br/>every model call<br/>hash-chained")]:::store

    classDef input fill:#1f6feb,color:#fff,stroke:#0b3d91,stroke-width:1px;
    classDef gate fill:#fff3cd,color:#3a2f11,stroke:#b8860b,stroke-width:1px;
    classDef store fill:#e6ffed,color:#0b2e13,stroke:#2da44e,stroke-width:1px;
    classDef ext fill:#f0f0f0,color:#222,stroke:#888,stroke-width:1px,stroke-dasharray:4 3;
    classDef stop fill:#ffe3e3,color:#5a0b0b,stroke:#d1242f,stroke-width:1px;
    classDef t1 fill:#e6ffed,color:#0b2e13,stroke:#2da44e;
    classDef t2 fill:#ddf4ff,color:#0b2e3a,stroke:#1f6feb;
    classDef t3 fill:#fff3cd,color:#3a2f11,stroke:#b8860b;
    classDef t4 fill:#ffe3e3,color:#5a0b0b,stroke:#d1242f,stroke-width:2px;
```

**Tier rules** (TSD §8.3):

| Tier | Where allowed | Provider boundary |
|---|---|---|
| **T1 Public** | All stores | Sent to model provider freely |
| **T2 Internal** | Control + tenant stores | Sent with logging |
| **T3 Confidential** | Tenant store only | Sent under ZDR; logged + hashed |
| **T4 Restricted** | Tenant store only; encrypt-at-rest, per-tenant KMS | **Never** sent without explicit per-record approval (BR-D-102) |

---

## Legend

| Shape / style | Meaning |
|---|---|
| Blue box | Service / agent stage |
| Green cylinder | Data store (Postgres, Vector DB, S3/MinIO, Vault, Git) |
| Yellow box | Maintenance / TLC loop |
| Grey dashed box | External system |
| Solid arrow | Synchronous call / artifact flow |
| Dashed arrow | Feedback loop / retrieval / async |
