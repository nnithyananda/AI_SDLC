---
title: Source Documents
type: reference
tags: [reference]
updated: 2026-05-30
---

# Source Documents

The authoritative inputs this build derives from. All live in the project root (`d:\AI SDLC\`).

| Document | What it is | Notes |
|---|---|---|
| `AI_Orchestrated_SDLC_Platform_BRD.md` (v0.3) | Business Requirements | 11 SDLC stages, KPIs K1–K10, FRs BR-F-*, NFRs BR-NF-*, autonomy matrix, phased plan |
| `AI_Orchestrated_SDLC_Platform_TSD.md` (v0.2) | Technical Specification | 3 planes + per-tenant layer, 21 components C1–C21, stack, PAL, audit schema, traceability matrix |
| `AI_Orchestrated_SDLC_Platform_Training_Guide.md` | Training / enablement | Referenced by BRD K8 certification |
| `AI_Orchestrated_SDLC_Hackathon_Strategy.docx` | Strategy | binary; not parsed |
| `AI_Orchestrated_SDLC_Platform_Opteamix.docx` | Platform overview | binary; not parsed |

## Anchors used most in the spine slice
- **C1** Control API, **C4** Auth/RBAC, **C5** Workflow Engine, **C6** Agent Runtime, **C13** Audit Log, **C20** Tenant Provisioning (TSD §5.2)
- **BR-F-101..105** Intake; **BR-F-1206** audit; **BR-F-1207** kill switch; **BR-F-1209** tenant isolation
- **BR-NF-101** isolation; **BR-NF-602** audit immutability; **K7** traceability
