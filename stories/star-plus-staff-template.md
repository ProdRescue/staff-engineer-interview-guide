# Staff-Grade STAR + Impact + Trade-Offs Story Template

Standard STAR (Situation, Task, Action, Result) works for mid-level and Senior loops, but it falls short at Staff (L6) and Principal (L7). Standard STAR rewards *task completion*. Staff loops evaluate *problem framing, rejected alternatives, organizational alignment, and operational durability*.

Use **STAR-IT** (Situation, Tension/Scope, Alternatives & Trade-Offs, Role & Actions, Impact, Takeaway/Reflection) for every story in your interview bank.

## The STAR-IT Structure (Target: 3 to 4 Minutes Spoken)

| Section | Time Budget | What Must Be Inside |
|---|---|---|
| **S — Situation & Scope** | 30s | Business context, system scale, and org footprint (number of teams, services, or users affected). |
| **T — Tension & Ambiguity** | 30s | Why this was hard *organizationally or technically*—conflicting goals, legacy constraints, or unclear ownership. |
| **A1 — Alternatives & Trade-Offs** | 45s | At least two serious options considered, why you rejected the runner-up, and the irreversible vs. reversible bet. |
| **A2 — Role & Actions** | 75s | *Your* specific leverage (RFC, spike, alignment, rollout guardrails, unblocking partner teams)—never a vague "we built it." |
| **R/I — Quantified Impact** | 30s | Before/after numbers (p99 latency, incident count, deployment frequency, infra cost %, engineering hours saved). |
| **T2 — Takeaway & Rollback/Failure Reflection** | 30s | What broke or went slower than expected, and what you would change next time. |

---

## Worked Story 1: Zero-Downtime Primary Database Migration Under Live Settlement Traffic

**Primary Signals:** Risk Management, Cross-Team Execution, Technical Judgment
**Scope:** 3 product teams, 1 shared PostgreSQL cluster (4.2 TB, ~18,000 writes/sec peak), strict zero-downtime SLA.

### Situation & Scope
Our core payments platform ran on a single PostgreSQL 12 primary that had grown to 4.2 TB with 18,000 peak writes/sec. Three teams—Checkout, Settlement, and Reporting—shared the cluster. Autovacuum wraparound risk and WAL replication lag had caused two P1 incidents in Q2, and upgrading in place required a maintenance window exceeding our contractual 99.99% availability SLA.

### Tension & Ambiguity
The Infrastructure team proposed a 4-hour Sunday maintenance window for an in-place `pg_upgrade`. Product and Enterprise Sales rejected any scheduled downtime because international merchants processed volume 24/7. Meanwhile, the three owning teams had different schemas inside the same database and no shared release schedule.

### Alternatives & Trade-Offs
1. **In-place `pg_upgrade` with maintenance window:** Lowest engineering effort (2 weeks), but violated merchant SLAs and carried high rollback risk if an extension failed mid-upgrade.
2. **Application-level dual writes from all 3 teams:** Avoided logical replication quirks, but required coordinated code changes across 14 microservices and introduced split-brain risk on partial failures.
3. **Logical replication to PostgreSQL 16 + PgBouncer cutover + read-parity verification (Chosen):** Kept application code untouched for 90% of services, allowed a 3-week shadow-read soak, and constrained downtime to a sub-15-second connection pause at PgBouncer. Trade-off: logical replication does not replicate DDL or sequences automatically, so we had to enforce a DDL freeze window and build sequence-sync automation.

### Role & Actions
- Authored the migration RFC and secured sign-off from all three engineering managers and the VP of Reliability.
- Audited every table for missing primary keys (found 7 legacy Reporting tables that broke logical replication) and landed non-blocking index additions ahead of time.
- Built a lightweight row-checksum comparator that sampled 5% of writes continuously and verified full-table counts every 6 hours between old and new clusters.
- Ran two full dress rehearsals in staging with replayed production read traffic, uncovering a query-plan regression on a composite index in PG 16 before touching production.
- Scripted the cutover runbook with explicit abort triggers (replication lag > 500ms, checksum mismatch > 0, or error rate > 0.05%) and configured reverse logical replication from PG 16 back to PG 12 for 72 hours post-cutover as an emergency fallback.

### Quantified Impact
- Completed the production cutover with **9 seconds of write pause** and zero dropped transactions (idempotent client retries absorbed the pause cleanly).
- Peak p99 query latency dropped **41%** (from 190ms to 112ms) and autovacuum-related P1 incidents dropped from **2 per quarter to 0** over the following 12 months.
- Freed the three product teams from a 6-month schema-change freeze.

### Takeaway & Reflection
We underestimated how long the DDL freeze would frustrate Reporting engineers during the 3-week soak. Next time, I would automate a lightweight DDL-replay pipeline or shorten the soak to 10 days once parity holds steady for 72 consecutive hours.

---

## Worked Story 2: Breaking a Monolith Bottleneck Across Four Product Teams

**Primary Signals:** Org-Wide Influence, Ambiguity Framing, Multiplier Effect
**Scope:** 4 product teams (~32 engineers), 1 shared Java monolith, 45+ daily PRs blocked by a single deploy queue.

### Situation & Scope
Engineering velocity had stalled across four product teams sharing a 600K-LOC monolith. Deployments took 75 minutes, failed ~22% of the time due to flaky cross-team integration tests, and any single rollback reverted changes from all four teams. Leadership initially asked for a "full microservices rewrite."

### Tension & Ambiguity
Each team blamed the other teams for breaking main. Two teams wanted to spin up independent Go services immediately; one team had a hard Q3 launch deadline and refused to pause feature work for an architecture overhaul.

### Alternatives & Trade-Offs
1. **Full microservices decomposition (Leadership's initial ask):** Clean long-term boundaries, but 12-18 months of dual maintenance, distributed transaction complexity, and zero relief for Q3 deadlines.
2. **CI-only optimization (faster runners + test splitting):** Shipped quick relief in 3 weeks, but left shared database tables and domain coupling untouched—regressions would keep returning.
3. **Modular monolith + targeted extraction of the single highest-churn boundary (Chosen):** Enforce strict compile-time module boundaries inside the repo, isolate test suites by module, and extract only the Notifications/Webhooks subsystem (which generated 38% of deploy failures and had clean async boundaries). Kept ACID transactions intact for the core order domain.

### Role & Actions
- Pulled 90 days of CI/CD telemetry and incident logs to show leadership that 38% of deploy failures came from one subsystem and 44% came from shared test fixtures—not from the monolith architecture itself.
- Wrote a 3-page technical strategy proposing a 2-quarter plan: Quarter 1 focused on module boundary enforcement (ArchUnit rules in CI) and test isolation; Quarter 2 extracted Webhooks behind a transactional outbox.
- Partnered with the team under the tightest Q3 deadline first, personally pairing with their tech lead to split their test fixture so they saw a 50% faster CI cycle in Week 3. That quick win turned a skeptic into the loudest advocate.
- Defined the ownership contract (CODEOWNERS, module-level SLIs, and a shared RFC template for cross-module schema changes) so the improvements held after I rotated off.

### Quantified Impact
- Median PR-to-production deploy time dropped from **75 minutes to 19 minutes**.
- Deploy failure rate fell from **22% to 4.5%**, and cross-team rollback incidents dropped by **78%** over two quarters.
- Avoided an estimated **12-18 months of premature microservices tax** while hitting the Q3 commercial launch on time.

### Takeaway & Reflection
Enforcing ArchUnit rules retroactively surfaced 60+ hidden cross-module imports. Instead of fixing all 60 up front (which slowed Week 2), I switched to a ratchet model—freezing existing violations in an allowlist while failing CI on any *new* violation. I would start with the ratchet model on Day 1 next time.

---

## Worked Story 3: Killing a Bad Architecture Proposal Diplomatically

**Primary Signals:** Strategic "No", Executive Disagreement, Technical Judgment
**Scope:** Platform + 2 Product teams, proposed custom in-house workflow engine.

### Situation & Scope
A respected Principal-track engineer on a partner team proposed building a custom distributed workflow orchestration engine from scratch to replace a mix of cron jobs and SQS workers. The proposal already had informal verbal support from a Director who liked the idea of "owning our core platform."

### Tension & Ambiguity
Publicly shooting down the RFC in a review meeting would have created political defensiveness and stalled a real reliability need (cron jobs *were* silently failing). At the same time, building a durable workflow engine with retries, timers, state replay, and versioning is a multi-year platform commitment that a 5-person team could not safely operate.

### Alternatives & Trade-Offs
1. **Build in-house workflow engine:** Total customization, zero vendor lock-in, but 6-9 months to reach basic durability and permanent on-call burden for distributed state bugs.
2. **Keep cron + SQS and add alerting:** Fast, but failed to solve multi-step sagas and compensating transactions needed by Billing.
3. **Adopt a battle-tested workflow engine (Temporal) behind a thin internal SDK (Chosen):** Covers 95% of requirements in 4 weeks, proven durability semantics, and keeps the internal team focused on domain workflows rather than state-machine internals. Trade-off: operational learning curve for the cluster (mitigated via managed cloud tier initially) and a small per-action hosting cost.

### Role & Actions
- Met 1:1 with the RFC author *before* the org-wide review. Validated the problem statement (cron observability and retry semantics were genuinely broken) and asked what specific requirements existing engines failed to meet.
- Co-wrote a 5-day evaluation rubric with the author: durability under worker crash, replay debugging, schema evolution, local developer ergonomics, and 2-year total engineering headcount cost.
- Ran a 3-day spike implementing our hardest billing saga in Temporal vs. a prototype of the custom engine, measuring failure recovery and code volume side by side.
- Presented the comparison jointly with the RFC author to the Director, framing the recommendation around *engineering opportunity cost* (shipping 3 revenue-facing billing workflows in Q2 instead of spending Q2-Q3 building infrastructure).

### Quantified Impact
- Redirected **~4 engineer-years of planned platform build** into product-facing reliability work.
- Migrated **11 critical cron/SQS workflows** onto the adopted engine within 8 weeks; silent job-drop incidents fell from **6 per quarter to 0**.
- Preserved a strong working relationship with the RFC author, who led the internal SDK rollout and earned credit for the faster delivery.

### Takeaway & Reflection
Meeting 1:1 before the public review was the difference between a constructive spike and a turf war. Next time, I would also align with Finance/Procurement earlier so the managed-service security review does not sit on the critical path for two weeks.

---

## Validate Your Own Story Bank

Put 4 to 6 of your own stories into JSON and run the included readiness scorer:

```bash
python3 tools/readiness-scorer/score_stories.py tools/readiness-scorer/sample_stories.json
```

*Need a structured workbook to turn raw project history into 15+ interview-ready behavioral stories? See the [STAR Story Bank for Behavioral Interviews](https://devrimozcay.gumroad.com/l/dsdufp?utm_source=github&utm_medium=readme&utm_campaign=staff-engineer-interview-guide).*
