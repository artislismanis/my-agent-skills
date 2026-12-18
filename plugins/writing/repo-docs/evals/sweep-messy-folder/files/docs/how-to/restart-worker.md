---
type: How-to
title: "Restart the worker"
description: "Steps to restart the queue worker."
status: stable
generated: { by: "human:sam", at: "2026-12-01T09:00:00Z" }
verified:
  - { by: "human:sam", at: "2026-12-01T10:00:00Z" }
stale_after: "2027-06-01T10:00:00Z"
---

## Steps

1. Run `systemctl restart worker`.

## Why the worker is built this way

The worker started as a cron job in 2023. We moved it to a long-running process because cron could not keep up, and we looked at Celery and RQ before writing our own. Celery was too heavy; RQ lacked priorities. This history explains most of its quirks.
