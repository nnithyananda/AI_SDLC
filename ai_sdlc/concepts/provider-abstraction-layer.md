---
title: Provider Abstraction Layer (PAL)
type: concept
tags: [concept, vendor-neutral]
updated: 2026-05-30
---

# Provider Abstraction Layer (PAL)

Generated **client applications** depend on vendors only through abstraction interfaces shipped in the patterns library (BRD principle, BR-F-207/1201, TSD §7.6). Applies to: AI/foundation model client (most stringent), cloud, object storage, secrets, message bus, observability emitter, database. Concrete provider configured at scaffold time, swappable without business-logic edits (BR-NF-704). ≥2 provider implementations per capability; CI runs an alternate-provider swap-test.

> Note: PAL constrains the *generated applications*. The **platform itself** uses its own chosen stack (decision [[decision-log|D5]]) — though our on-prem posture means the platform also avoids cloud lock-in.

Built in [[subproject-d-knowledge-plane]]. Not part of the spine slice.
