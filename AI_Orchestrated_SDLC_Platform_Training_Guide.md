# Employee Training Guide
## AI-Orchestrated SDLC Platform

*Opteamix internal — for delivery, platform, and operations staff*

---

## 1. Document Control

| Field | Value |
|---|---|
| Document Title | AI-Orchestrated SDLC Platform — Employee Training Guide |
| Version | 0.2 (Draft for review) |
| Status | Draft |
| Document Owner | Head of L&D, Opteamix |
| Primary Approver | CTO, Opteamix |
| Co-Approvers | Head of Platform Engineering, Heads of Practice, Head of HR |
| Distribution | Opteamix Internal — All Engineering, Delivery, and Platform staff |
| Effective Date | TBD upon approval |
| Review Cadence | Quarterly; whenever a foundation model version changes; after every incident classified as training-related |

### Change Log
| Version | Date | Author | Change Summary |
|---|---|---|---|
| 0.1 | 2026-05-13 | L&D + Platform Engineering | Initial draft built on approved actor model and BRD v0.1 |
| 0.2 | 2026-05-13 | L&D + Platform Engineering | Aligned with BRD v0.3 and TSD v0.2. Added foundational module F8 (Vendor Neutrality & PAL, mandatory, 2h) — foundational total now 22h. Extended Principal Architect module PA1 to include PAL stewardship. Added Engineering module E9 (Working with the PAL) and Platform Engineer module PE10 (PAL Design and Authoring). Added Lab L11 (Provider Swap Exercise). Updated learning paths totals, module catalog, lab catalog, and cross-references |

### Cross-references
- `AI_Orchestrated_SDLC_Platform_BRD.md` v0.3 — defines what the platform must do.
- `AI_Orchestrated_SDLC_Platform_TSD.md` v0.2 — defines how the platform is built; trainees in deeper tracks (Principal Architect, Platform Engineer, DevSecOps) read named sections of the TSD.
- Actor model captured in plan file `read-ai-orchestrated-sdlc-platform-optea-typed-thompson.md`.

---

## 2. Purpose & Strategic Context

The AI-Orchestrated SDLC Platform changes how Opteamix delivers software. It does not eliminate human roles, but it changes what humans do day-to-day: less manual code production, more intent definition, governance, exception handling, and judgment on AI output. **This shift only delivers the promised KPI improvements if people are trained to operate within the new model.** A platform without trained operators is a liability.

This guide exists to:
1. Equip every Opteamix employee whose work touches the SDLC with the literacy and skills required by the platform.
2. Develop role-specific depth where the platform requires it most (Principal Architects, DevSecOps, Platform Engineers).
3. Build a measurable internal proficiency framework (Aware → Practitioner → Lead) tied to engagement assignment policy.
4. Address the human reality of the shift: career progression, what skills become differentiators, what work changes — honestly and on the record.
5. Sustain organizational learning as foundation models, agents, and the platform evolve.

**Tie to platform KPIs.** The platform's success KPIs (BRD §5.2) include K8: % workforce certified at Practitioner or higher. This guide is the operational mechanism for that metric.

---

## 3. Target Audiences

Seven internal roles are addressed. Every Opteamix employee whose work touches delivery completes the foundational track; role-specific tracks apply on top.

| Role | Primary platform interaction | Headcount priority |
|---|---|---|
| **Principal Architects** | Approve ADRs, steward patterns library, govern agent evolution | High — small, central, high-leverage |
| **Technical Managers** | Engagement intake, supervise AI orchestration, stakeholder comms | High — every engagement has one |
| **Engineering Teams (junior / mid / senior)** | Daily operation of Implementer; review AI output; exception work | Highest — bulk of workforce |
| **DevSecOps Engineers** | Security gates, compliance, AI incident response, kill switches | High — gatekeepers |
| **QE / Test Engineers** | Operate Test Generator; mutation testing; exploratory testing | High |
| **Platform Engineers** | Build and maintain the platform itself: agents, prompts, evals, infra | Highest depth — small team |
| **Documentation / Technical Writers** | Operate Doc Writer; ADR craft; runbook quality | Medium |

Roles outside the SDLC (sales, marketing, support, finance, recruiting) receive an abbreviated AI literacy briefing (separate program, not covered here).

---

## 4. Competency Framework

A skills × roles matrix. **R** = Required, **D** = Desirable, **N** = Not Required.

| Skill | Principal Arch | TM | Engineer | DevSecOps | QE | Platform Eng | Tech Writer |
|---|---|---|---|---|---|---|---|
| AI literacy (LLM basics, failure modes) | R | R | R | R | R | R | R |
| Prompt engineering & context engineering | R | D | R | D | D | R | D |
| Agent operation (using platform agents productively) | R | R | R | R | R | R | R |
| Governance, audit, AI Risk Register | R | R | D | R | D | R | D |
| Security for AI (threat model, prompt injection) | R | D | D | R | D | R | N |
| Eval design (golden tasks, regression policy) | R | N | D | D | R | R | N |
| Debugging AI outputs (root-cause analysis) | R | N | R | R | R | R | N |
| Code review of AI-generated code | R | D | R | R | D | R | N |
| ADR writing & architecture review | R | D | D | N | N | D | D |
| Test strategy with AI (incl. mutation testing) | D | N | R | N | R | D | N |
| Observability instrumentation | D | N | R | R | D | R | N |
| Incident response for AI-specific failures | D | N | D | R | N | R | N |
| Change management & communication | D | R | D | D | D | D | R |

---

## 5. Foundational Track (Mandatory for All Roles)

Every employee covered by this guide completes the foundational track before role-specific tracks. The track is **22 hours** total and designed to be completable within one working week using a blend of self-paced and instructor-led formats.

| Module | Title | Duration | Format | Assessment |
|---|---|---|---|---|
| **F1** | AI Literacy for Engineering | 4h | Self-paced + 1h instructor Q&A | Multiple-choice quiz, 80% pass |
| **F2** | The Opteamix AI SDLC Platform Overview | 4h | Instructor-led (live or recorded) | Short-answer assessment + walkthrough of a sample engagement |
| **F3** | Responsible AI & Ethics | 2h | Self-paced + case discussion | Case-study response (rubric-scored) |
| **F4** | Security Essentials for AI | 3h | Instructor-led | Scenario quiz (8 scenarios) |
| **F5** | Effective Prompting & Context Engineering | 3h | Hands-on workshop | Lab submission (Lab L1) |
| **F6** | Reading and Reviewing AI-Generated Code | 3h | Hands-on workshop | Lab submission (Lab L2) |
| **F7** | Audit, Traceability, and the Risk Register | 1h | Self-paced | Short quiz |
| **F8** | Vendor Neutrality and the Provider Abstraction Layer (PAL) | 2h | Instructor-led + walkthrough | Lab submission (Lab L11 short version) + quiz |

### F1 — AI Literacy for Engineering (4h)
**Objectives:** Understand what LLMs are, what they can and cannot reliably do, common failure modes (hallucination, capability/context-window mismatch, prompt sensitivity), the difference between a model and an agent, what tools/tool-use enable.
**Topics:** Tokens and context windows; sampling and temperature; system vs. user prompts; tool use; agentic loops; latency and cost; the difference between Opus, Sonnet, and Haiku tiers and when each is appropriate.
**Outcome:** Trainee can read an agent invocation log and explain what happened.

### F2 — The Opteamix AI SDLC Platform Overview (4h)
**Objectives:** Internalize the actor model, the eleven SDLC stages, the human/AI responsibility split, the operating principles, the governance posture.
**Topics:** Walkthrough of each of the 11 stages with input/output/gate; the "one brain per task" principle; "standards as code"; separation of implementer and reviewer; human approval at irreversible boundaries; the BRD as the platform's source of truth.
**Outcome:** Trainee can describe, for any SDLC stage, who the actor is, what they do, and what gates apply.

### F3 — Responsible AI & Ethics (2h)
**Objectives:** Understand the obligations Opteamix accepts when it puts AI in front of client work.
**Topics:** IP and licensing of AI-generated code; data handling tiers (T1–T4); EU AI Act risk classification at a working level; client disclosure obligations; what to do when an agent produces output that feels wrong; the do/don't list.
**Outcome:** Trainee can recognize and escalate ethics-relevant situations rather than route around them.

### F4 — Security Essentials for AI (3h)
**Objectives:** Working understanding of the AI-specific threat model and the platform controls that defend against it.
**Topics:** The 7-threat model (prompt injection, data exfiltration, supply chain via AI, IP contamination, insecure output, capability creep, audit gap); recognizing prompt injection in BRDs, code, dependencies, user data; how kill switches work; what to do when something seems off.
**Outcome:** Trainee can spot a likely prompt injection in a sample artifact and knows the escalation path.

### F5 — Effective Prompting & Context Engineering (3h)
**Objectives:** Practical fluency in working with the platform's agents.
**Topics:** Writing clear intent; providing the right context (not more); referencing patterns/standards; iterating productively when an agent goes off-track; recognizing when to stop iterating and take over manually.
**Outcome:** Trainee can drive an agent to a useful result on a non-trivial task in under 30 minutes (Lab L1).

### F6 — Reading and Reviewing AI-Generated Code (3h)
**Objectives:** Develop the specific skill of reviewing code that the trainee did not write but that looks plausible.
**Topics:** Why "looks right" is dangerous; common AI failure patterns (silent skip, wrong-edge-case handling, plausible-but-incorrect references, fabricated APIs); review heuristics; using the Code Reviewer agent as a co-reviewer not a substitute.
**Outcome:** Trainee can complete Lab L2 (review a seeded-with-defects AI PR) catching ≥ 80% of defects.

### F7 — Audit, Traceability, and the Risk Register (1h)
**Objectives:** Understand the audit trail every action creates and the trainee's responsibilities within it.
**Topics:** What gets logged; how to read an audit log; how to use it during incident review; the AI Risk Register and the trainee's responsibility to flag new risks.
**Outcome:** Trainee can locate the audit trail for a given artifact in under 5 minutes.

### F8 — Vendor Neutrality and the Provider Abstraction Layer (PAL) (2h)
**Objectives:** Internalize the principle that applications produced by the platform are vendor-agnostic by default, with AI model/provider portability as the most stringent case. Recognize the PAL in the patterns library, understand why it exists, and know how to work within it rather than around it.
**Topics:** Why vendor neutrality is a commercial commitment Opteamix makes to clients (BR-NF-703); the PAL structure per pattern (`pal/llm/`, `pal/object_storage/`, `pal/secrets/`, `pal/messaging/`, `pal/telemetry/`, `pal/database/` — TSD §7.6); the rule that AI model selection is always behind an abstraction (BR-F-207); how `spec.yaml` selects providers at scaffold time (no hard-coded providers in business logic); the vendor-lock-in exception path (BR-F-208); common pitfalls (leaky abstractions, premature complexity, lowest-common-denominator features); when an explicit vendor-specific path is the right answer and how to record it.
**Outcome:** Trainee can: (a) identify whether a piece of code is correctly routed through the PAL, (b) configure an alternate AI provider in `spec.yaml`, (c) recognize when a proposed vendor-specific dependency requires an ADR exception, and (d) explain the PAL principle to a client in plain language.

---

## 6. Role-Specific Tracks

### 6.1 Principal Architects (32h additional)

**Audience:** Senior architects responsible for approved-patterns library, ADR approval, agent governance.

**Prerequisites:** Foundational track complete; 5+ years architecture experience.

**Modules:**
| Module | Title | Duration | Assessment |
|---|---|---|---|
| PA1 | Stewardship of the Approved-Patterns Library (including PAL design for each pattern) | 6h | Add a new pattern to the library with a working PAL (rubric-scored) |
| PA2 | Architecture Eval Design | 6h | Design golden tasks for the Architect agent |
| PA3 | ADR Review with AI Proposals | 6h | Review 3 sample AI-proposed architectures (rubric) |
| PA4 | Agent Evolution Governance | 6h | Approve a prompt-change PR with eval analysis |
| PA5 | Deviation & Exception Management (incl. vendor-lock-in exceptions BR-F-208) | 4h | Adjudicate 3 deviation requests including one vendor-specific exception (rubric) |
| PA6 | Quarterly Platform Review Mechanics | 4h | Co-run a mock quarterly review |

**Capstone:** Lead Phase 1 onboarding for one engagement, from intake through signed ADR.

---

### 6.2 Technical Managers (16h additional)

**Audience:** Engagement TMs supervising AI-orchestrated delivery.

**Prerequisites:** Foundational track complete; previously held delivery accountability for ≥ 1 engagement.

**Modules:**
| Module | Title | Duration | Assessment |
|---|---|---|---|
| TM1 | Engagement Intake with AI | 4h | Run end-to-end intake on a sandboxed BRD (Lab L3) |
| TM2 | Supervising AI Orchestration in a Delivery | 4h | Triage exercise (rubric) |
| TM3 | Stakeholder Communication About AI Work | 3h | Mock client conversation (peer review) |
| TM4 | Escalation Playbooks | 3h | Resolve 5 sample escalations (rubric) |
| TM5 | Commercial Implications & Cost Tracking | 2h | Interpret a cost report; identify two optimizations |

**Capstone:** Successfully complete intake-through-Phase-1-midpoint on a real engagement under mentorship.

---

### 6.3 Engineering Teams (26h, tiered)

**Audience:** All software engineers using the platform on engagements. Tiered: Junior (J), Mid (M), Senior (S).

**Prerequisites:** Foundational track complete.

**Modules:**
| Module | Title | Duration | Audience | Assessment |
|---|---|---|---|---|
| E1 | Operating the Implementer Agent Productively | 4h | J / M / S | Lab L4 (drive Implementer through a small story) |
| E2 | Code Review of AI Output (Advanced) | 4h | M / S | Lab L5 (find seeded defects in larger PR) |
| E3 | Exception Handling: When AI Stalls | 3h | M / S | Resolve 3 stalled-agent scenarios |
| E4 | Complex Integration Work AI Cannot Reliably Do | 4h | S | Design exercise (rubric) |
| E5 | Test-Driven Collaboration with the Agent | 3h | J / M / S | Lab L6 (spec-first feature flow) |
| E6 | When to Take Over Manually | 2h | J / M / S | Decision-tree exercise |
| E7 | Working Within Tenant Isolation Controls | 2h | J / M / S | Quiz |
| E8 | Engineering Career Progression in the AI-Augmented Model | 2h | J / M / S | Self-reflection submission |
| E9 | Working with the Provider Abstraction Layer (PAL) | 2h | J / M / S | Lab L11 (provider swap on a sample feature) |

**Tier completion expectation:**
- **Junior** completes E1, E5, E6, E7, E8, E9 (15h).
- **Mid** completes E1, E2, E3, E5, E6, E7, E8, E9 (22h).
- **Senior** completes all (26h).

**Capstone:** Complete ≥ 5 merged AI-paired PRs on a real engagement with first-pass acceptance ≥ Practitioner threshold.

---

### 6.4 DevSecOps Engineers (32h additional)

**Audience:** Engineers responsible for security gates, compliance, infrastructure approvals, AI incident response.

**Prerequisites:** Foundational track complete; existing DevSecOps experience.

**Modules:**
| Module | Title | Duration | Assessment |
|---|---|---|---|
| DS1 | The Agent Permission Model in Depth | 4h | Configure permissions for a new agent (rubric) |
| DS2 | IaC Governance in the Platform | 4h | Approve / reject 5 Terraform plans (rubric) |
| DS3 | SAST / Dependency / Secret / License Scan Triage in Agent Flow | 6h | Triage exercise with 20 findings (rubric) |
| DS4 | AI-Specific Incident Response | 6h | Lead a tabletop incident (peer-reviewed) |
| DS5 | Kill Switch Operation & Drills | 2h | Lab L7 (operate kill switch in simulated incident) |
| DS6 | AI Risk Register Operation | 4h | Quarterly review of mock risk register |
| DS7 | Compliance Evidence Collection (SOC 2, ISO 27001) | 6h | Compile evidence package for a control |

**Capstone:** Own the security and compliance posture for a proving-engagement-scale workload through Phase 1 exit.

---

### 6.5 QE / Test Engineers (24h additional)

**Audience:** Test engineers and QE leads operating the Test Generator agent and owning quality.

**Prerequisites:** Foundational track complete.

**Modules:**
| Module | Title | Duration | Assessment |
|---|---|---|---|
| QE1 | Operating the Test Generator Agent | 4h | Lab L8 (generate test suite for a sample feature) |
| QE2 | Mutation Testing Practice | 6h | Achieve target mutation score on a seeded codebase |
| QE3 | Exploratory Testing in an AI-Assisted Flow | 4h | Find ≥ 5 defects the agent missed (rubric) |
| QE4 | Acceptance Criteria Authoring for Spec-Driven Tests | 4h | Author criteria for 3 user stories (peer reviewed) |
| QE5 | Eval Set Curation for the QE Agent | 4h | Add 5 golden tasks to the QE agent's eval set |
| QE6 | Reporting Quality Posture to Stakeholders | 2h | Mock quality status review |

**Capstone:** Own QA for an engagement through Phase 1 exit with mutation score ≥ K4 target.

---

### 6.6 Platform Engineers (44h additional)

**Audience:** Engineers who build and maintain the platform itself: agents, prompts, eval harness, infrastructure.

**Prerequisites:** Foundational track complete; deep engineering background; selected via internal application.

**Modules:**
| Module | Title | Duration | Assessment |
|---|---|---|---|
| PE1 | Agent Design Deep Dive | 6h | Design a new agent (rubric) |
| PE2 | Prompt Engineering Advanced | 4h | Improve a prompt; measurable eval delta required |
| PE3 | Claude Agent SDK Hands-On | 6h | Build a working sample agent end-to-end |
| PE4 | Eval Harness (`inspect-ai`) Operation | 6h | Add a new eval suite for a new skill |
| PE5 | Golden Task Curation | 4h | Curate a 30-task golden set for a target agent |
| PE6 | Scaffold Template Authoring | 4h | Author and publish a new scaffold template |
| PE7 | Platform On-Call & Reliability | 4h | Complete on-call shadow shift |
| PE8 | Cost Optimization (caching, tiering, batching) | 4h | Drive a measurable cost reduction on a target agent |
| PE9 | Model Migration & Multi-Provider Posture | 2h | Plan and execute a migration on a sandbox agent |
| PE10 | PAL Design and Authoring | 4h | Author a new PAL capability (e.g., new LLM provider implementation) and ship it through the agent eval gate |

**Capstone:** Ship one agent improvement (new agent, prompt revision, new eval suite, or scaffold template) with measurable eval delta and Principal-Architect approval.

---

### 6.7 Documentation / Technical Writers (12h additional)

**Audience:** Tech writers operating the Doc Writer agent and owning documentation quality.

**Prerequisites:** Foundational track complete.

**Modules:**
| Module | Title | Duration | Assessment |
|---|---|---|---|
| TW1 | Operating the Doc Writer Agent | 3h | Lab L9 (drive Doc Writer through a doc set) |
| TW2 | ADR Craft and Review | 3h | Author one ADR; review three |
| TW3 | Runbook Quality | 3h | Author a runbook for a real alert (peer reviewed) |
| TW4 | Doc Review of AI Output | 3h | Catch ≥ 80% seeded defects in a generated doc set |

**Capstone:** Own documentation for an engagement through Phase 1 exit.

---

## 7. Learning Paths & Time Investment

| Role | Foundational | Role-Specific | Capstone effort | Total formal hours | Recommended sequencing |
|---|---|---|---|---|---|
| Principal Architect | 22h | 32h | ~20h shadow | 54h + capstone | Foundational → PA1–6 in order → capstone within 60 days |
| Technical Manager | 22h | 16h | ~20h shadow | 38h + capstone | Foundational → TM1–5 → capstone within 45 days |
| Engineer (Junior) | 22h | 15h | ~10h | 37h + capstone | Foundational → E1, E5, E6, E7, E8, E9 → capstone |
| Engineer (Mid) | 22h | 22h | ~15h | 44h + capstone | Foundational → E1, E2, E3, E5–E9 → capstone |
| Engineer (Senior) | 22h | 26h | ~15h | 48h + capstone | Foundational → E1–E9 → capstone |
| DevSecOps | 22h | 32h | ~20h | 54h + capstone | Foundational → DS1–7 → capstone |
| QE | 22h | 24h | ~15h | 46h + capstone | Foundational → QE1–6 → capstone |
| Platform Engineer | 22h | 44h | ~20h | 66h + capstone | Foundational → PE1–10 → capstone |
| Tech Writer | 22h | 12h | ~10h | 34h + capstone | Foundational → TW1–4 → capstone |

**Format mix:**
- Foundational: 30% self-paced, 50% instructor-led, 20% labs.
- Role-specific: 20% self-paced, 30% instructor-led, 50% labs and capstone.

---

## 8. Hands-on Labs & Sandboxes

Labs run in a dedicated sandbox tenant provisioned per cohort. Every lab has objectives, setup, success criteria.

| ID | Title | Used by | Objective | Success Criterion |
|---|---|---|---|---|
| **L1** | Driving an Agent to a Useful Result | All (F5) | Use the Implementer agent to complete a small story | Working code merged in sandbox repo within 30 min |
| **L2** | Reviewing AI-Generated Code with Seeded Defects | All (F6) | Find seeded defects in a generated PR | ≥ 80% of seeded defects identified |
| **L3** | Engagement Intake End-to-End | TM (TM1) | Run intake on a sandboxed BRD producing a valid `spec.yaml` | `spec.yaml` passes schema validation; no unresolved P0 ambiguities |
| **L4** | Driving the Implementer Through a Story | Eng (E1) | Pair with the Implementer to deliver a small story | Green CI; PR meets first-pass review criteria |
| **L5** | Advanced AI PR Review | Eng (E2) | Catch defects in a larger seeded PR | ≥ 85% defect identification |
| **L6** | Spec-First Feature Flow | Eng (E5) | Implement feature driven from acceptance criteria | Tests derived from spec, not implementation |
| **L7** | Kill Switch Operation in Simulated Incident | DevSecOps (DS5) | Operate the kill switch under time pressure | Switch operated within 2 min of incident declaration |
| **L8** | Test Generator with Mutation Targets | QE (QE1) | Generate a test suite meeting mutation threshold | Mutation score ≥ 70% on sample codebase |
| **L9** | Doc Writer Through a Doc Set | Tech Writer (TW1) | Produce README, ADR, runbook for a sample feature | Docs pass peer-review rubric |
| **L10** | Prompt-Injection Red-Team Triage | DevSecOps (DS4) + Platform Eng | Triage a discovered prompt-injection attempt | Correct classification, escalation, and remediation path identified |
| **L11** | Provider Swap Exercise (PAL) | All (F8 short version); Eng (E9 full version); Platform Eng (PE10 advanced) | Swap an engagement's AI model provider via `spec.yaml` configuration only; run the pattern's `pal-swap-test`; explain the change | Provider successfully swapped without business-logic edits; swap test green; trainee can articulate why the PAL exists and where it would leak |

**Sandbox lifecycle:** Each trainee receives a per-cohort sandbox tenant active for the duration of training plus 30 days. Anthropic API key budget capped per trainee (see §12).

---

## 9. Proficiency Levels

Three levels per role. Levels are operationally distinguishable: an assessor can objectively classify any employee given evidence.

| Level | Definition | Evidence Required |
|---|---|---|
| **Aware** | Completed foundational track | F1–F8 passing assessments on file |
| **Practitioner** | Completed role-specific track and capstone | All role modules passing; capstone signed off by named mentor |
| **Lead** | Practitioner + mentored 3+ engagements + contributed to platform IP | Mentorship record + IP contribution (new pattern / scaffold / eval / runbook) accepted into versioned repos |

**Engagement assignment policy (target state by Phase 2 exit):**
- Lead role on an engagement requires Practitioner-or-Lead at that role.
- Principal Architect involvement requires Lead level.
- Trainees may participate on engagements only under direct mentorship of a Practitioner-or-Lead in the same role.

---

## 10. Internal Certification

**Assessment design:**
- Foundational: assessments listed in §5.
- Role-specific: per-module assessments listed in §6.
- Capstone: rubric-scored by named mentor + secondary reviewer.

**Scoring:**
- Module assessments: 80% pass threshold (configurable per module).
- Capstone: pass / refer / fail with written feedback.

**Badging:** Internal digital badges per role × level. Visible in the internal staffing/profile system. Used in engagement assignment workflow.

**Recertification:** Annual lightweight recertification (4h) covering platform changes and new threats; mandatory whenever the foundation model is upgraded by a major version (e.g., Sonnet 4.6 → 4.7 → 5.0).

---

## 11. Cadence

| Cadence Element | Frequency | Owner |
|---|---|---|
| Onboarding (foundational + initial role-specific) | First 30 days for new hires | L&D |
| Role-specific completion | Within 90 days of onboarding | L&D + Practice Head |
| Capstone | Within 6 months of onboarding | Mentor + Practice Head |
| Quarterly refresher | Every quarter, 4h per role | L&D + Platform Eng |
| Office hours | Monthly, drop-in, 1h per role group | Platform Eng + Principal Architects |
| Post-incident review participation | Within 5 working days of any sev-1/sev-2 incident | DevSecOps + Platform Eng |
| Model-upgrade refresh | On every foundation model major version change | Platform Eng + L&D |
| Annual recertification | Annually per employee | L&D |

---

## 12. Tooling & Resource Access

| Resource | Provisioning | Owner |
|---|---|---|
| Per-trainee sandbox tenant (repo, cloud, secrets, vector store) | Auto-provisioned at cohort start | Platform Eng |
| Anthropic API key with training budget cap | Issued at cohort start; capped per trainee (e.g., $X per cohort) | Platform Eng + Finance |
| Read-only access to approved-patterns library | Granted at foundational completion | Principal Architects |
| Write access to patterns library (proposing new patterns) | Granted at Practitioner | Principal Architects |
| Eval harness access | Granted at Platform Engineer track start | Platform Eng |
| Audit log read access (own engagements) | Granted at foundational completion | DevSecOps |
| Audit log read access (all engagements) | Granted at Principal Architect / DevSecOps Lead level | DevSecOps |
| Internal Slack/Teams training channel | Open to all | L&D |
| Learning Management System (LMS) | All trainees | L&D |
| Lab environment lifecycle: sandbox auto-tears down 30 days after last access | — | Platform Eng |

---

## 13. Training Effectiveness KPIs

The training program is measured. Targets review quarterly.

| KPI | Definition | Phase 1 Target | Phase 2 Target | Phase 3 Target |
|---|---|---|---|---|
| **T1 — Certification Coverage (matches BRD K8)** | % of delivery workforce at Practitioner+ | 25% | 60% | 85% |
| **T2 — Time-to-Productivity** | Days from training completion to first AI-paired PR meeting first-pass acceptance bar | ≤ 30 days median | ≤ 14 days median | ≤ 7 days median |
| **T3 — Proficiency / Engagement Correlation** | Statistical correlation between average trainee level on an engagement and engagement KPI outcomes | Tracked, baselined | Positive correlation demonstrated | r ≥ 0.4 |
| **T4 — Knowledge Retention** | Re-assessment score 90 days post-foundational | ≥ 70% pass | ≥ 80% pass | ≥ 85% pass |
| **T5 — Trainee NPS** | Standard NPS on training program | ≥ 30 | ≥ 50 | ≥ 60 |
| **T6 — Training Drop-Out Rate** | % of trainees not completing assigned track within target window | ≤ 20% | ≤ 10% | ≤ 5% |
| **T7 — Capstone Pass Rate (first attempt)** | % capstones passing on first review | ≥ 60% | ≥ 75% | ≥ 85% |

---

## 14. Change Management & Culture

This section is mandatory reading. The platform changes how Opteamix delivers; that change has to be led, not announced.

### 14.1 The "Will AI Replace Me?" Question
Address it directly. The platform changes the **shape** of work, not the **need for engineers**. Specifically:
- **What shrinks:** repetitive scaffolding, boilerplate writing, mechanical test creation, formatting/documentation, first-pass code review on routine changes.
- **What grows:** intent definition, architecture judgment, exception handling, agent governance, evaluation design, integration and modernization work, security-for-AI, client trust and communication.
- **What stays human and gets more important:** judgment under ambiguity, deciding what should be built, owning irreversible decisions, owning customer relationships.

The honest position: **roles do not disappear, but the skill mix that determines seniority will shift.** Engineers who become fluent in operating, governing, and improving AI agents will lead. Engineers who refuse to engage will plateau.

### 14.2 Career Progression in the AI-Augmented Model
- Junior engineers are expected to reach Practitioner level within 12 months; this becomes a promotion gate.
- Mid engineers gain leverage by operating agents well; differentiation comes from exception handling and integration depth.
- Senior engineers are expected to contribute to platform IP (a pattern, scaffold, agent skill, or eval) annually.
- Principal Architects' work shifts toward stewarding the patterns library and governing agent evolution; less day-to-day project architecture, more standards.
- A new career stream — **Platform Engineer / AI Engineer** — opens with parallel leveling to existing engineering.

### 14.3 Communications Cadence
| Audience | Cadence | Owner |
|---|---|---|
| All-hands update on platform progress | Quarterly | CTO |
| Engineering town hall with platform updates | Monthly | Head of Platform Eng |
| Per-practice updates | Monthly | Heads of Practice |
| Manager talking points pack | Refreshed quarterly | L&D + Internal Comms |
| Anonymous Q&A inbox (platform / training / career questions) | Always-on, weekly digest published | L&D + HR |

### 14.4 Leadership Talking Points (refresh quarterly)
1. **Why we are doing this.** Industry shift; competitive window; client expectation.
2. **What is changing for you.** Specific examples from your role.
3. **What is not changing.** Customer obligations; quality bar; governance.
4. **How we will support you.** Training program; sandbox; mentorship; certification.
5. **How we will measure success.** Platform KPIs; training KPIs; engagement outcomes.
6. **What we ask of you.** Engage with training; honest feedback; flag what isn't working.

### 14.5 Cultural Tone
- Honesty over euphemism. Engineers respect leaders who name the shift.
- Curiosity over compliance. Treat the platform as a craft to learn, not a mandate to obey.
- Psychological safety on AI failures. An engineer who reports an AI mistake or near-miss helps the platform; punishing reporters is a fast way to lose the program.
- IP recognition. Engineers whose patterns / evals / runbooks are accepted into platform IP get visible credit.

---

## 15. Trainer & Faculty Plan

### 15.1 Faculty Sourcing
| Source | Role | Notes |
|---|---|---|
| **Internal Principal Architects** | Lead PA modules, Architecture-related foundational content | Required participation as part of role |
| **Internal Platform Engineers** | Lead PE modules, advanced foundational labs | Required for Platform Eng team |
| **Internal DevSecOps leads** | Lead DS modules, F4 Security Essentials | Required participation |
| **Senior delivery engineers (Lead level)** | Lead E modules, mentor capstones | Volunteer + recognition mechanism |
| **External Anthropic-provided content** | Foundational F1 supplementation; model-upgrade refreshes | Procured |
| **External vendor sessions (security, testing tools)** | Tooling-specific modules | Procured ad-hoc |
| **Guest speakers from past client engagements** | Real-world context segments | Coordinated with delivery |

### 15.2 Train-the-Trainer Pipeline
- New trainers shadow two cohorts before solo delivery.
- All trainers re-certify annually.
- A small honorarium / recognition for active trainers built into the performance review framework.

### 15.3 Content Maintenance
- Every module has a named owner.
- Owners review their module quarterly.
- Mandatory refresh when: foundation model version changes, an incident references the module, eval data show a knowledge gap.

---

## 16. Appendix A — Module Catalog (Reference)

Compact catalog of every module with code, hours, format, prerequisites, learning objectives. Used by L&D to schedule and by trainees to plan.

| Code | Title | Hours | Format | Prereqs | Objective |
|---|---|---|---|---|---|
| F1 | AI Literacy for Engineering | 4 | Self-paced + Q&A | — | Working understanding of LLMs and agents |
| F2 | The Opteamix AI SDLC Platform Overview | 4 | Instructor-led | F1 | Internalize the actor model |
| F3 | Responsible AI & Ethics | 2 | Self-paced + case | F1 | Recognize and escalate ethics issues |
| F4 | Security Essentials for AI | 3 | Instructor-led | F1 | Working AI threat-model fluency |
| F5 | Effective Prompting & Context Engineering | 3 | Workshop | F1, F2 | Practical agent operation |
| F6 | Reading and Reviewing AI-Generated Code | 3 | Workshop | F1, F5 | AI-output review skill |
| F7 | Audit, Traceability, and the Risk Register | 1 | Self-paced | F2 | Use audit log; flag risks |
| F8 | Vendor Neutrality and the Provider Abstraction Layer (PAL) | 2 | Instructor-led + walkthrough | F2 | Identify PAL use; configure alternate provider; recognize lock-in exception |
| PA1 | Stewardship of Approved-Patterns Library | 6 | Instructor + lab | Foundational | Steward the library |
| PA2 | Architecture Eval Design | 6 | Workshop | PA1 | Design Architect agent evals |
| PA3 | ADR Review with AI Proposals | 6 | Workshop | PA1 | Review AI architecture proposals |
| PA4 | Agent Evolution Governance | 6 | Workshop | PA2 | Approve agent changes with eval analysis |
| PA5 | Deviation & Exception Management | 4 | Workshop | PA1 | Adjudicate exceptions |
| PA6 | Quarterly Platform Review Mechanics | 4 | Workshop | PA1–5 | Co-run reviews |
| TM1 | Engagement Intake with AI | 4 | Workshop | Foundational | Run intake to spec.yaml |
| TM2 | Supervising AI Orchestration in a Delivery | 4 | Workshop | TM1 | Day-to-day supervision |
| TM3 | Stakeholder Communication About AI Work | 3 | Workshop | TM1 | Client and stakeholder comms |
| TM4 | Escalation Playbooks | 3 | Workshop | TM1, TM2 | Handle escalations |
| TM5 | Commercial Implications & Cost Tracking | 2 | Self-paced | TM1 | Read cost reports |
| E1 | Operating the Implementer Agent Productively | 4 | Workshop | Foundational | Drive Implementer well |
| E2 | Code Review of AI Output (Advanced) | 4 | Workshop | E1 | Advanced AI PR review |
| E3 | Exception Handling: When AI Stalls | 3 | Workshop | E1 | Unstick stalled agents |
| E4 | Complex Integration Work AI Cannot Reliably Do | 4 | Workshop | E1, E2 | Identify and own complex work |
| E5 | Test-Driven Collaboration with the Agent | 3 | Workshop | E1 | Spec-first development |
| E6 | When to Take Over Manually | 2 | Workshop | E1 | Manual takeover decision |
| E7 | Working Within Tenant Isolation Controls | 2 | Self-paced | Foundational | Operate within isolation |
| E8 | Engineering Career Progression in the AI-Augmented Model | 2 | Discussion | Foundational | Plan career growth |
| E9 | Working with the Provider Abstraction Layer (PAL) | 2 | Workshop | F8 | Configure providers via spec; avoid PAL bypass; recognize when to escalate vendor-specific need |
| DS1 | The Agent Permission Model in Depth | 4 | Workshop | Foundational | Permission design |
| DS2 | IaC Governance in the Platform | 4 | Workshop | DS1 | IaC approvals |
| DS3 | SAST / Dependency / Secret / License Scan Triage | 6 | Workshop | Foundational | Scan triage |
| DS4 | AI-Specific Incident Response | 6 | Tabletop | DS1–3 | Run incident response |
| DS5 | Kill Switch Operation & Drills | 2 | Lab | DS4 | Operate kill switch |
| DS6 | AI Risk Register Operation | 4 | Workshop | DS1, DS4 | Run register |
| DS7 | Compliance Evidence Collection | 6 | Workshop | DS1, DS6 | Evidence packaging |
| QE1 | Operating the Test Generator Agent | 4 | Workshop | Foundational | Drive Test Generator |
| QE2 | Mutation Testing Practice | 6 | Workshop | QE1 | Mutation analysis |
| QE3 | Exploratory Testing in an AI-Assisted Flow | 4 | Workshop | QE1 | Exploratory testing |
| QE4 | Acceptance Criteria Authoring | 4 | Workshop | Foundational | Spec-driven testing |
| QE5 | Eval Set Curation for the QE Agent | 4 | Workshop | QE1, QE2 | Curate evals |
| QE6 | Reporting Quality Posture | 2 | Workshop | QE1–5 | Quality reporting |
| PE1 | Agent Design Deep Dive | 6 | Workshop | Foundational | Design agents |
| PE2 | Prompt Engineering Advanced | 4 | Workshop | PE1 | Advanced prompting |
| PE3 | Claude Agent SDK Hands-On | 6 | Lab | PE1, PE2 | SDK fluency |
| PE4 | Eval Harness (`inspect-ai`) Operation | 6 | Lab | PE1 | Eval operation |
| PE5 | Golden Task Curation | 4 | Workshop | PE4 | Golden task quality |
| PE6 | Scaffold Template Authoring | 4 | Workshop | PE1 | Authoring templates |
| PE7 | Platform On-Call & Reliability | 4 | Shadow shift | PE1–3 | Reliability ownership |
| PE8 | Cost Optimization | 4 | Workshop | PE1, PE3 | Drive measurable cost reduction |
| PE9 | Model Migration & Multi-Provider Posture | 2 | Workshop | PE3 | Execute migrations |
| PE10 | PAL Design and Authoring | 4 | Workshop + lab | F8, PE1 | Author a new PAL capability or provider implementation |
| TW1 | Operating the Doc Writer Agent | 3 | Workshop | Foundational | Drive Doc Writer |
| TW2 | ADR Craft and Review | 3 | Workshop | TW1 | ADR quality |
| TW3 | Runbook Quality | 3 | Workshop | TW1 | Runbook authoring |
| TW4 | Doc Review of AI Output | 3 | Workshop | TW1 | Doc review |

---

## 17. Appendix B — Lab Catalog (Reference)

| ID | Title | Setup | Rubric (summary) |
|---|---|---|---|
| L1 | Driving an Agent to a Useful Result | Sandbox repo, small story brief | Working code merged within 30 min; agent log reviewed |
| L2 | Reviewing AI-Generated Code with Seeded Defects | Pre-built PR with 5 seeded defects | ≥ 80% defect identification with rationale |
| L3 | Engagement Intake End-to-End | Sandboxed BRD (3 user stories, mixed tiers) | `spec.yaml` schema-valid; ambiguities documented; assumptions initialed |
| L4 | Driving the Implementer Through a Story | Sandbox repo + story brief | Green CI; PR meets first-pass review rubric; ≤ 1h elapsed |
| L5 | Advanced AI PR Review | 500+ LOC PR with 8 seeded defects (including subtle) | ≥ 85% identification including subtle defects |
| L6 | Spec-First Feature Flow | Acceptance criteria only, no implementation hint | Tests derived from spec, not implementation; tests pass |
| L7 | Kill Switch Operation in Simulated Incident | Simulated runaway agent in sandbox | Switch operated within 2 min of declaration; incident timeline drafted |
| L8 | Test Generator with Mutation Targets | Sample codebase | Mutation score ≥ 70% achieved |
| L9 | Doc Writer Through a Doc Set | Sample feature spec | README + ADR + runbook pass peer-review rubric |
| L10 | Prompt-Injection Red-Team Triage | Discovered prompt-injection sample with multiple plausible classifications | Correct classification; correct escalation; remediation plan |
| L11 | Provider Swap Exercise (PAL) | Sandbox engagement scaffolded against one AI provider; alternate provider configured in PAL | Swap completed via `spec.yaml` config only; `pal-swap-test` green; no business-logic edits required |

---

## 18. Approval & Sign-Off

| Role | Name | Signature | Date |
|---|---|---|---|
| Head of L&D | _________________________ | _________________________ | __________ |
| Chief Technology Officer | _________________________ | _________________________ | __________ |
| Head of Platform Engineering | _________________________ | _________________________ | __________ |
| Heads of Practice (per vertical) | _________________________ | _________________________ | __________ |
| Head of HR | _________________________ | _________________________ | __________ |
| Head of Security & Compliance | _________________________ | _________________________ | __________ |

---

*End of Employee Training Guide.*
