# Staff Engineer Interview Guide (L6 / L7)

A practical interview and promotion handbook for Senior Software Engineers targeting **Staff (L6)** and **Principal (L7)** loops at US and European tech companies. Built around how hiring committees actually calibrate Staff scope: architectural judgment under constraints, cross-team alignment without formal authority, multi-quarter migration safety, and measurable organizational impact.

No generic interview trivia. Every guide, worked story, template, and CLI check focuses on the concrete signals that separate an L6 hire from an L5 down-level.

## Quick Navigation

| Track | File | What You Get |
|---|---|---|
| **Leveling Bar** | [`loops/staff-vs-senior-bar.md`](loops/staff-vs-senior-bar.md) | 6-dimension Senior vs. Staff vs. Principal rubric + Weak/Senior/Staff answer comparisons |
| **Architecture Round** | [`loops/architecture-and-strategy-round.md`](loops/architecture-and-strategy-round.md) | 60-minute Staff architecture & RFC round timeline, failure-mode drills, phased cutover playbook |
| **Behavioral & Influence** | [`loops/behavioral-and-influence.md`](loops/behavioral-and-influence.md) | L6 question taxonomy, executive pushback, rescuing stalled migrations, follow-up probes |
| **Worked Stories** | [`stories/star-plus-staff-template.md`](stories/star-plus-staff-template.md) | STAR-IT template + 3 complete worked Staff stories (DB migration, monolith split, killing a bad RFC) |
| **Promotion Packet** | [`promotion/promo-packet-blueprint.md`](promotion/promo-packet-blueprint.md) | 5-section promo packet blueprint, calibration pitfalls, and 90-day pre-promo checklist |
| **RFC Template** | [`templates/rfc-and-technical-strategy-template.md`](templates/rfc-and-technical-strategy-template.md) | Production-ready Staff RFC template (Non-Goals, Trade-Offs, Blast Radius, Rollback) |
| **Readiness CLI** | [`tools/readiness-scorer/`](tools/readiness-scorer/) | Zero-dependency Python 3 CLI that scores your story bank against L6 signals |

---

## Staff Interview Loop & Signal Matrix

```mermaid
flowchart TB
    Loop[Staff / Principal Interview Loop] --> R1[Architecture & Technical Strategy]
    Loop --> R2[Execution, Scope & Delivery]
    Loop --> R3[Technical Leadership & Influence]
    Loop --> R4[Organizational Impact & Multiplier]

    R1 --> S1[Constraints & Non-Goals<br/>Explicit Trade-Off Bets<br/>Failure Modes & Blast Radius]
    R2 --> S2[Multi-Quarter Migrations<br/>Zero-Downtime Cutovers<br/>Rollback Boundaries]
    R3 --> S3[Alignment Without Authority<br/>Executive Pushback With Data<br/>Killing Bad Proposals]
    R4 --> S4[Cross-Team Paved Roads<br/>Raising RFC / Review Bar<br/>Mentoring Senior Engineers]
```

## How Staff Loops Differ From Senior Loops

| Axis | Senior (L5) Expectation | Staff (L6) Expectation | Principal (L7) Expectation |
|---|---|---|---|
| **Unit of Ownership** | Complex service or feature within one team | Multi-team system, platform boundary, or multi-quarter initiative (2-5 teams) | Multi-year technical strategy across an org or business unit (5+ teams) |
| **Problem Framing** | Solves a well-defined technical problem cleanly | Defines the real problem when stakeholders disagree; writes non-goals first | Spots systemic architectural or business risks 12-24 months ahead |
| **Trade-Offs** | Knows standard patterns and edge cases | Weighs reversibility, migration tax, on-call load, and org capacity | Sets org-wide invariants and paved roads that govern dozens of systems |
| **Rollout & Risk** | Adds tests, alerts, and basic retries | Designs shadow reads, dual-writes, parity diffs, and explicit abort triggers | Eliminates entire failure classes via org-wide reliability standards |
| **Influence** | Collaborates smoothly with immediate peers and PM | Aligns teams with conflicting OKRs through RFCs, spikes, and telemetry | Aligns VPs, Directors, and Staff peers on capital and org boundaries |

---

## Validate Your Story Bank (Runnable CLI)

Before your loop, audit your behavioral stories against L6 signals using the included zero-dependency Python 3 tool:

```bash
# Run the readiness scorer on the sample story bank
python3 tools/readiness-scorer/score_stories.py tools/readiness-scorer/sample_stories.json

# Emit structured JSON output
python3 tools/readiness-scorer/score_stories.py tools/readiness-scorer/sample_stories.json --json

# Run the full unit test suite
python3 -m unittest discover -s tools/readiness-scorer -v
```

The CLI checks every story for multi-team scope, quantified metrics, explicit alternatives and trade-off rationale, cross-team alignment actions, and failure/rollback reflection, then reports any uncovered L6 competencies.

---

## Suggested 2-Week Prep Path

1. **Days 1-3 (Calibrate):** Read [`loops/staff-vs-senior-bar.md`](loops/staff-vs-senior-bar.md) and audit your last 2-3 years of work for 4-6 multi-team projects.
2. **Days 4-6 (Build Your Story Bank):** Write your stories using [`stories/star-plus-staff-template.md`](stories/star-plus-staff-template.md) and run `score_stories.py` until every L6 competency is covered with zero gaps.
3. **Days 7-10 (Architecture & Strategy):** Practice 60-minute timed architecture rounds using [`loops/architecture-and-strategy-round.md`](loops/architecture-and-strategy-round.md) and draft one full RFC with [`templates/rfc-and-technical-strategy-template.md`](templates/rfc-and-technical-strategy-template.md).
4. **Days 11-14 (Probes & Pushback):** Drill executive disagreement, scope cuts, and follow-up probes from [`loops/behavioral-and-influence.md`](loops/behavioral-and-influence.md).

---

## Go Deeper (ProdRescue Engineering Kits)

This repository covers the core L6/L7 frameworks, rubrics, templates, and story-scoring CLI. If you want full question banks, worked walkthroughs, and timed round prep built by ProdRescue:

- **[Senior Interview Operating System](https://store.prodrescueai.com/l/oordy?utm_source=github&utm_medium=readme&utm_campaign=staff-engineer-interview-guide)**: Complete Senior-to-Staff interview prep bundle focused on winning Staff system design follow-ups and leadership rounds.
- **[Staff Engineer Behavioral Interview Answers](https://store.prodrescueai.com/l/bzcdg?utm_source=github&utm_medium=readme&utm_campaign=staff-engineer-interview-guide)**: 20 Staff behavioral questions answered side-by-side at Weak, Senior, and Staff level with calibration commentary.
- **[Staff Behavioral Interview Cram Kit](https://store.prodrescueai.com/l/cgdaci?utm_source=github&utm_medium=readme&utm_campaign=staff-engineer-interview-guide)**: Fast-turnaround upgrade playbook for rewriting Senior-sounding behavioral answers into Staff-level stories.
- **[STAR Story Bank for Behavioral Interviews](https://store.prodrescueai.com/l/dsdufp?utm_source=github&utm_medium=readme&utm_campaign=staff-engineer-interview-guide)**: Structured story inventory and templates for turning engineering projects into sharp impact stories instead of task lists.
- **[Coding Interview Playbook for Senior and Staff Engineers](https://store.prodrescueai.com/l/dbgsz?utm_source=github&utm_medium=readme&utm_campaign=staff-engineer-interview-guide)**: Timed coding round drills and pattern refresher built for experienced engineers returning to live coding loops.
- **[AI Assisted Coding Interview Prep](https://store.prodrescueai.com/l/sepxzp?utm_source=github&utm_medium=readme&utm_campaign=staff-engineer-interview-guide)**: How to demonstrate Senior/Staff architectural judgment, verification discipline, and debugging speed in loops where AI coding tools are permitted.

For system design interview preparation across Senior and Staff loops, see [ProdRescue system design interview prep](https://www.prodrescueai.com/system-design-interview-prep). The full catalog is on the [ProdRescue playbooks and resources page](https://www.prodrescueai.com/resources).

### Follow ProdRescue Writing
- **Medium:** [Devrim Ozcay | Founder, ProdRescue](https://medium.com/@devrimozcay)
- **Substack:** [The Engineering Insider | ProdRescue](https://devrimozcay1.substack.com/)

---

## Contributing & License

Contributions that improve technical accuracy, add realistic Staff-level failure modes, or expand the readiness scorer tests are welcome. See [`CONTRIBUTING.md`](CONTRIBUTING.md).

Released under the [MIT License](LICENSE).
