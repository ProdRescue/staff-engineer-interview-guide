# Staff Story Bank Readiness Scorer

A zero-dependency Python 3 CLI that scores your behavioral interview story bank against Staff (L6) engineering signals.

## What It Checks

For each story in your JSON file (100 points total):
1. **Multi-Team Scope (20 pts):** `teams_involved >= 2`
2. **Quantified Impact (20 pts):** At least 2 concrete numeric before/after metrics
3. **Explicit Trade-Offs (20 pts):** At least 2 distinct alternatives considered + substantive rationale
4. **Cross-Team Alignment (20 pts):** At least 2 concrete influence/alignment actions (RFCs, spikes, negotiations)
5. **Failure / Rollback Reflection (20 pts):** Explicit reflection on what broke, rollback triggers, or lessons learned

At the bank level, it also verifies you have at least **4 distinct stories** covering all **6 core L6 competencies**:
`org_influence`, `executive_disagreement`, `ambiguity_framing`, `high_stakes_failure`, `multiplier_effect`, `strategic_no`.

## Usage

```bash
# Human-readable readiness report
python3 tools/readiness-scorer/score_stories.py tools/readiness-scorer/sample_stories.json

# Structured JSON output
python3 tools/readiness-scorer/score_stories.py tools/readiness-scorer/sample_stories.json --json

# Custom average score threshold
python3 tools/readiness-scorer/score_stories.py tools/readiness-scorer/sample_stories.json --min-score 85
```

## Exit Codes
- `0`: Story bank meets the L6 readiness bar.
- `1`: Story bank has signal or competency coverage gaps.
- `2`: Missing file or malformed JSON input.

## Run Tests

```bash
python3 -m unittest discover -s tools/readiness-scorer -v
```
