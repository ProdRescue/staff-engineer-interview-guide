# The 60-Minute Staff Architecture & Technical Strategy Round

At Senior (L5), system design interviews test whether you can assemble scalable components cleanly. At Staff (L6) and Principal (L7), the architecture round shifts from *greenfield box-drawing* to *technical strategy under real-world constraints*: legacy migration, organizational ownership, partial failures, cost ceilings, and multi-quarter execution.

## How a 60-Minute Staff Architecture Round Unfolds

```mermaid
sequenceDiagram
    participant C as Candidate (L6/L7)
    participant I as Interviewer (Staff/Principal)
    Note over C,I: Minutes 0-10: Problem Framing & Constraints
    C->>I: Clarify business goal, SLA/SLO, org boundaries, legacy state
    I-->>C: Confirms constraints + hidden bottleneck (e.g. 4 teams share DB)
    Note over C,I: Minutes 10-25: High-Level Architecture & Key Bets
    C->>I: Present 2 candidate architectures + explicit trade-off matrix
    C->>I: Commit to Option B, state invariants and non-goals
    Note over C,I: Minutes 25-45: Deep Dive & Failure Modes
    I->>C: Stress-test hot keys, region loss, schema drift, poison pills
    C-->>I: Walk through blast radius, backpressure, idempotency, degradation
    Note over C,I: Minutes 45-55: Multi-Quarter Migration & Rollout
    C->>I: Phased cutover (shadow read -> dual write -> backfill -> flip)
    C->>I: Rollback triggers, operational ownership, team sequencing
    Note over C,I: Minutes 55-60: Risks & Next 90 Days
    C->>I: Name the riskiest assumption and how to validate it in Week 1
```

## Phase-by-Phase Execution Playbook

### Phase 1: Problem Framing & Constraints (Minutes 0-10)
Do not ask generic checklist questions ("How many DAU? Read-heavy or write-heavy?") on autopilot. Ask questions that change the architecture:
- **What is the actual failure cost?** Is a duplicate write a minor UX annoyance or a regulatory/financial audit violation?
- **What exists today?** Are we designing greenfield or carving a capability out of a live monolith with 150 tables and 40 engineers deploying daily?
- **Who owns and operates this after launch?** A design that requires a dedicated 5-person SRE team to run Kafka + Flink + Cassandra is a non-starter if a single 6-person product team owns it.
- **What is the time horizon?** Are we solving for the next 18 months of growth (2-3x) or a 10x step change?

Write down **3-4 explicit Non-Goals** on the whiteboard. Non-goals prove you can bound ambiguity.

### Phase 2: Candidate Architectures & Explicit Bets (Minutes 10-25)
Strong Staff candidates rarely present only one design. Sketch the core data flow, then frame the **one or two load-bearing architectural decisions** as explicit options.

Example trade-off table for decoupling a billing ledger from a monolith:

| Criterion | Option A: Synchronous RPC to New Ledger Service | Option B: Transactional Outbox + Async Event Stream |
|---|---|---|
| **Consistency** | Strong consistency per request | Eventual consistency (seconds); requires idempotent consumers |
| **Latency Impact** | Adds network hop + tail latency on checkout hot path | Zero added latency on checkout commit path |
| **Failure Coupling** | Ledger outage blocks checkout unless circuit-broken | Checkout stays up; ledger drains backlog on recovery |
| **Operational Complexity** | Low (standard REST/gRPC + retries) | Medium (outbox table, CDC/poller, DLQ, lag alerts) |
| **Migration Effort** | High risk on cutover day | Clean shadow-mode comparison before traffic flip |

State your pick clearly: *"For checkout-to-ledger, I pick Option B because checkout availability is a hard revenue invariant and accounting tolerates a 5-second settlement lag—provided we enforce idempotency keys and automated daily reconciliation."*

### Phase 3: Deep Dive & Failure Modes (Minutes 25-45)
Wait for the interviewer to steer, or proactively pick the two riskiest subsystems. Every deep dive should cover four angles:
1. **Data invariants:** What must *never* happen? (Double-charge, lost ack, split-brain leader, stale permissions cached past revocation SLA.)
2. **Tail latency & contention:** Hot partitions, lock contention, GC pauses, connection pool exhaustion, retry storms.
3. **Graceful degradation:** When Dependency X is slow (not down—*slow*, hanging at 10s), what happens to thread pools and callers? Specify timeouts, bounded queues, circuit breakers, and fallback responses.
4. **Observability:** Which exact SLIs (not vanity metrics) prove the system is healthy?

### Phase 4: Multi-Quarter Migration & Org Execution (Minutes 45-55)
This is where Staff candidates separate cleanly from Senior candidates. Show how you get from the legacy state to the target state with zero big-bang cutovers:

```mermaid
flowchart LR
    A[Phase 1: Schema & Shadow Write] --> B[Phase 2: Historical Backfill]
    B --> C[Phase 3: Shadow Read & Parity Diff]
    C --> D{Mismatch < 0.001% for 14 days?}
    D -- No --> E[Fix Drift & Re-Verify]
    E --> C
    D -- Yes --> F[Phase 4: Canary Read Cutover 1% -> 10% -> 100%]
    F --> G[Phase 5: Flip Write Authority & Deprecate Legacy]
```

Call out the **rollback boundary**: up to Phase 4, rollback is a feature-flag flip. Once Phase 5 flips write authority, rollback requires reverse-syncing writes back to the legacy store for a defined soak window (e.g., 14 days). Naming that irreversibility point signals real production scars.

### Phase 5: Riskiest Assumption & First 30 Days (Minutes 55-60)
End by naming what could invalidate your design:
- *"My biggest unknown is whether the legacy monolith has undocumented direct SQL writes bypassing the service layer. In Week 1, I would enable query logging / read-replica audit sampling before writing a single line of migration code."*

## Common Interviewer Follow-Ups & Staff-Level Responses

| Follow-Up Probe | What the Interviewer Is Testing | Staff-Level Pivot |
|---|---|---|
| "What if this needs to run in 3 regions?" | Active-active vs. active-passive judgment, data residency, write routing. | Ask if writes must be multi-master. Default to regional cell sharding (home region per tenant) before reaching for global consensus. |
| "Leadership says you only have 6 weeks, not 6 months." | Scope cutting without creating permanent architectural debt. | Separate the one-way-door contract (API/schema/event envelope) from the two-way-door internals. Ship the contract + simple implementation now; defer optimizations. |
| "Two product teams refuse to adopt your new API." | Influence without authority, adoption ergonomics. | Diagnose *why* (missing features, migration cost, misaligned OKRs). Build a compatibility adapter, migrate the first team yourself to prove ROI, and tie adoption to an existing pain point (e.g., incident load). |
| "How do you know your backfill didn't corrupt data?" | Data integrity rigor. | Continuous checksum/row-level comparator running in shadow mode, sampling + full-table hash verification, and an automated drift alert before flipping reads. |

## Signal Checklist for This Round
- [ ] Framed business goal, operational constraints, and explicit non-goals before drawing.
- [ ] Compared at least two concrete options with honest trade-offs.
- [ ] Addressed slow dependencies, retry amplification, and data invariants—not just happy-path throughput.
- [ ] Designed a phased, zero-downtime migration path with clear rollback boundaries.
- [ ] Accounted for team ownership, on-call burden, and adoption friction.
