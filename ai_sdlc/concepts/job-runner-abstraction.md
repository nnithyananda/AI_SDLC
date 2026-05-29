---
title: JobRunner Abstraction
type: concept
tags: [concept, architecture]
updated: 2026-05-30
---

# JobRunner Abstraction

The seam that lets an agent invocation run as a **Docker container locally** and a **Kubernetes `Job` in deploy** without changing the workflow code. Forced by decision [[decision-log|D7]] (Compose dev + Helm/K8s deploy).

The Temporal worker talks to one interface:
```
JobRunner.run(JobSpec) -> JobHandle
JobRunner.status(JobHandle) -> JobStatus
JobRunner.logs(JobHandle) -> stream
```
with `DockerJobRunner` and `K8sJobRunner` implementations. `JobSpec` carries: image, tenant-scoped identity ref, mounted context bundle, egress allow-list, resource limits, read-only rootfs.

This is the contract [[subproject-b-agent-runtime]] extends — getting it right in [[subproject-a-platform-spine]] means B is an extension, not a rewrite.
