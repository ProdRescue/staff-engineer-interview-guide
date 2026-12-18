# Contributing to Staff Engineer Interview Guide

Thanks for helping keep this handbook sharp, practical, and grounded in real Staff (L6) and Principal (L7) engineering loops.

## What Makes a Good Contribution
- Concrete Staff-level follow-up questions and trade-off discussions drawn from real production systems.
- Clearer failure-mode examples, migration rollback patterns, or RFC review criteria.
- Bug fixes, edge-case coverage, or new L6 signal checks in [`tools/readiness-scorer/`](tools/readiness-scorer/) accompanied by unit tests.

## Editorial Standards
- Write in direct, concrete engineering prose. Avoid buzzwords and filler.
- Never include product pricing, fabricated testimonials, or unverified claims.
- Keep all code in `tools/readiness-scorer/` restricted to the Python 3 standard library so the CLI runs anywhere with zero external dependencies.

## Before Opening a Pull Request
1. Run the unit tests locally:
   ```bash
   python3 -m unittest discover -s tools/readiness-scorer -v
   ```
2. Verify the sample story bank passes:
   ```bash
   python3 tools/readiness-scorer/score_stories.py tools/readiness-scorer/sample_stories.json
   ```
3. Confirm all relative Markdown links resolve cleanly.
