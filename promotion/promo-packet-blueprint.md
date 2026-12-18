# Staff (L6) Promotion Packet Blueprint & Calibration Guide

Whether you are preparing for an internal Staff promotion or collecting evidence for an external L6 interview loop, the underlying artifact is the same: **verifiable evidence that you already operate at Staff scope**.

Calibration committees do not promote on potential, tenure, or effort. They promote on *sustained, documented impact across team boundaries*—usually across at least 2 consecutive review cycles (6-12 months).

## The Five-Section Staff Promotion Packet

### Section 1: Executive Summary (Half Page Max)
A committee member spending 5 minutes on your packet before calibration should be able to answer three questions immediately:
1. **What is this engineer's Staff archetype?** (Tech Lead across 2-4 teams, Architect, Solver of deep existential problems, or Right Hand to an org leader.)
2. **What are the 2-3 flagship initiatives that prove L6 scope?**
3. **What measurable business or engineering outcome changed because of them?**

Avoid vague claims ("drove architectural excellence"). Use concrete anchors: *"Led the zero-downtime Postgres 16 migration across 3 teams (4.2 TB, 18K writes/sec), cutting peak p99 latency by 41% and eliminating autovacuum P1s."*

### Section 2: Flagship Initiatives (2 to 3 Deep Dives)
For each initiative, structure the evidence in 5 tight bullets:
- **Problem & Ambiguity:** What was broken, why it was non-obvious, and who owned what before you stepped in.
- **Technical Strategy & Trade-Offs:** Link directly to the RFC/ADR. Name the key decision and rejected alternative.
- **Cross-Team Execution:** Which teams were involved, what friction existed, and how you unblocked adoption.
- **Verified Outcome:** Hard metrics (latency, error rate, incident count, deploy velocity, infra cost %, customer retention) with links to dashboards or postmortems.
- **Durability:** How the system runs today without your daily intervention.

### Section 3: Multiplier & Organizational Leverage
Staff engineers make the org stronger even when they are not writing the code. Include concrete artifacts:
- **RFCs / Design Reviews:** Number of cross-team RFCs reviewed where your feedback prevented a production risk or simplified scope (link 3-5 specific comments/docs).
- **Paved Roads & Tooling:** Libraries, CI checks, templates, or observability standards adopted by 3+ teams.
- **Mentorship & Hiring:** Senior engineers you mentored to promotion or independent ownership; interview loop calibration or rubric improvements.

### Section 4: Peer & Stakeholder Evidence (Who Should Write Your Feedback)
Weak packets rely only on teammates inside your own squad. Strong L6 packets pull feedback from four distinct angles:
1. **1-2 Staff/Principal peers** who reviewed your RFCs and can vouch for your technical bar.
2. **1-2 Engineering Managers outside your direct team** whose teams adopted your architecture or were unblocked by your work.
3. **1 Product or Business stakeholder (PM/Director)** who can speak to business framing and trade-off judgment.
4. **1-2 Senior engineers you mentored or led** on a multi-team project.

Give each reviewer a 3-bullet reminder of the shared work and ask them to focus on *scope, judgment, and impact*—not just "great teammate."

### Section 5: Growth Trajectory & Next-Level Scope
Half a page showing where you are taking the organization over the next 12 months. This proves your flagship project was not a one-off lucky break.

---

## Six Calibration Committee Pitfalls (Why Strong Seniors Get Deferred)

| Pitfall | How Committees Phrase the Rejection | How to Prevent It |
|---|---|---|
| **Hero Coding / Single-Team Depth** | "Strongest coder on the team, but operates as a super-Senior." | Shift 30-40% of your energy to cross-team boundaries, RFC alignment, and delegating execution to Senior peers. |
| **Invisible Glue Work** | "Helpful everywhere, hard to point to one Staff-sized outcome." | Anchor your packet on 2 unmistakable flagship outcomes; list glue work as supporting multiplier evidence, never the headline. |
| **No Business Tie-In** | "Impressive technical refactor, unclear why the business needed it now." | Lead every initiative with the business or operational pain (SLA risk, launch blocker, incident load, infra cost %). |
| **Missing Peer-Level Sponsorship** | "Their manager loves them, but no Staff+ engineer outside the team knows their work." | Actively participate in org-wide RFC reviews and architecture forums 6+ months before promo submission. |
| **Unverified Metrics** | "Claims 'significant improvement' without before/after numbers." | Snapshot baseline metrics *before* starting any project (p99, CI time, page count, cost) and link the dashboards. |
| **Single-Cycle Spike** | "Great Q3 project, let's see if it sustains in Q4." | Build a rolling evidence log over 2-3 quarters so sustained L6 behavior is undeniable. |

---

## 90-Day Pre-Promotion Readiness Checklist

### Days 1-30: Audit & Gap Closure
- [ ] Map your last 12 months of work against the 6 dimensions in [`loops/staff-vs-senior-bar.md`](../loops/staff-vs-senior-bar.md).
- [ ] Identify the single biggest gap (usually cross-org visibility, written strategy, or quantified metrics) and confirm it explicitly with your manager.
- [ ] Snapshot baseline dashboards for all active initiatives.

### Days 31-60: Artifact Polish & Peer Alignment
- [ ] Ensure your 2 flagship initiatives have clean, readable RFCs, architecture diagrams, and post-launch metric readouts.
- [ ] Present one technical strategy or postmortem learning at an org-wide engineering forum.
- [ ] Align with your manager on the 5-6 peer/stakeholder reviewers who will submit calibration feedback.

### Days 61-90: Packet Draft & Stress-Test
- [ ] Draft the full packet and ask one trusted Staff/Principal engineer *outside* your team to red-team it like a skeptical committee member.
- [ ] Cut any bullet that describes effort ("worked hard on", "participated in") instead of decision + outcome.
- [ ] Verify every link, dashboard, and metric is accessible to reviewers outside your team.
