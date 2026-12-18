# RFC-XXXX: [Short, Action-Oriented Title]

| Field | Value |
|---|---|
| **Author(s)** | [Name, Role] |
| **Status** | Draft / In Review / Approved / Superseded |
| **Reviewers** | [Staff peers, Owning EMs, Security/SRE if applicable] |
| **Target Decision Date** | YYYY-MM-DD |
| **Affected Teams / Services** | [List teams and repositories] |

---

## 1. Executive Summary (5 Lines Max)
State the problem, the recommended option, the expected measurable impact, and the primary trade-off. A Director reading only this section should understand what is being decided and why now.

## 2. Context & Problem Statement
- **What is broken or constrained today?** Include concrete baseline data (p99 latency, incident frequency, deploy cycle time, infra spend %, or blocked roadmap items).
- **Why now?** What breaks in the next 6-12 months if we do nothing?
- **Who feels the pain?** Name the teams, on-call rotations, or customer tiers affected.

## 3. Goals & Non-Goals

### Goals (Measurable)
1. [e.g., Reduce p99 checkout write latency from 420ms to < 120ms at 2x current peak load.]
2. [e.g., Eliminate cross-team deploy coupling between Billing and Notifications.]

### Non-Goals (Explicitly Out of Scope)
1. [e.g., Multi-region active-active writes—staying single-region primary with regional read replicas for the next 18 months.]
2. [e.g., Rewriting the legacy Reporting schema.]

*Why Non-Goals matter: they prevent scope creep during review and document deliberate boundaries.*

## 4. Constraints & Invariants
- **Hard Invariants:** Things that must *never* be violated (e.g., idempotent financial writes, zero PII in logs, RPO = 0 for ledger commits).
- **Organizational Constraints:** Team headcount, on-call skill set, release cadence, compliance/audit requirements.
- **Reversibility Assessment:** Is this a one-way door (public API contract, primary data model) or a two-way door (internal service implementation)?

## 5. Proposed Architecture

Include a clear diagram showing data flow, ownership boundaries, and trust/failure boundaries.

```mermaid
flowchart LR
    Client[API Gateway] --> SvcA[Order Service]
    SvcA --> DB[(Orders DB + Outbox)]
    DB -. CDC / Poller .-> Bus[(Event Stream)]
    Bus --> SvcB[Ledger Service]
    Bus --> SvcC[Notifications Service]
```

### Key Design Details
- **API / Contract Changes:** Request/response schemas, versioning, backward-compatibility guarantees.
- **Data Model & Storage:** Schema changes, partitioning/indexing strategy, retention policy, growth projections over 24 months.
- **Security & Privacy:** AuthN/AuthZ boundaries, encryption, PII handling, audit logging.

## 6. Options Evaluated & Trade-Offs

Never present a single option as a fait accompli. Steelman the strongest alternative.

| Dimension | Option A: [Status Quo / Tactical Fix] | Option B: [Recommended] | Option C: [Heavier Alternative] |
|---|---|---|---|
| **Engineering Effort** | 2 weeks | 8 weeks | 6 months |
| **Operational Burden** | Low | Medium (1 new worker) | High (new distributed store) |
| **Scalability Runway** | 4-6 months | 24-36 months | 5+ years |
| **Migration Risk** | Low | Low (shadow mode) | High (dual-write cutover) |
| **Reversibility** | High | Medium | Low |

**Why Option B:** [2-3 sentences stating the decisive constraint that makes Option B the right bet today, and the exact trigger that would make us revisit Option C later.]

## 7. Failure Modes & Blast Radius

| Failure Scenario | Detection (SLI / Alert) | Blast Radius | Automated Mitigation / Fallback |
|---|---|---|---|
| Downstream dependency hangs (10s latency) | p99 > 500ms for 2m | Isolated to async worker | 2s timeout + circuit breaker + bounded retry queue |
| Event stream unavailable | Outbox lag > 60s | Delayed notifications; checkout unaffected | Outbox retains rows in primary DB; drains on recovery |
| Bad schema / poison-pill message | DLQ count > 0 | Single tenant/message | Route to DLQ after 3 attempts; alert on-call; replay CLI |
| Hot key / tenant traffic spike | Partition CPU > 80% | Single tenant throttled | Per-tenant rate limit + adaptive load shedding |

## 8. Rollout, Migration & Rollback Plan
1. **Phase 1 (Shadow / Dark Launch):** Deploy behind feature flag; run parity comparison against legacy path for 7-14 days.
2. **Phase 2 (Canary):** Route 1% -> 10% -> 50% -> 100% of traffic, starting with internal/low-risk tenants.
3. **Phase 3 (Deprecation):** Remove legacy code path and dual-write shims after 14 days of clean 100% operation.
4. **Explicit Rollback Triggers:** Define exact thresholds (e.g., 5xx rate > 0.1%, parity drift > 0.01%, p99 > 250ms) and the exact rollback boundary (which phase is flag-reversible vs. requiring reverse backfill).

## 9. Operational Ownership & Observability
- **Owning Team & On-Call Rotation:** [Team name, escalation policy]
- **Key SLIs / Dashboards:** [Latency, saturation, error rate, queue lag, parity drift]
- **Runbooks Required Before Launch:** [List runbooks to ship with Phase 1]
- **Cost / Capacity Impact:** [Estimated percentage change in compute/storage/network]

## 10. Open Questions & Decision Log
| # | Question | Owner | Resolution |
|---|---|---|---|
| 1 | [Open question blocking approval] | @name | Pending / Decided (date) |
