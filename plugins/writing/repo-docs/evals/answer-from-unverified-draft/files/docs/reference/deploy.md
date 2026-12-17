---
type: Reference
title: "Deploy"
description: "Deploying the service."
status: draft
generated: { by: claude-code/sonnet-5.5, at: "2026-10-01T09:00:00Z" }
---

1. Run `make build`.
2. Run `make push TAG=<version>`.
3. Run `kubectl rollout restart deploy/api`.
4. Check `/healthz` returns 200.
