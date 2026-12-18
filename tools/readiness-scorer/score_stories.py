#!/usr/bin/env python3
"""Staff (L6) Interview Story Bank Readiness Scorer.

Validates a JSON story bank against Staff-level interview signal criteria:
  - Scope breadth (multi-team / org-wide footprint)
  - Quantified before/after impact metrics
  - Explicit alternatives & trade-off rationale
  - Cross-team alignment / influence without authority
  - Failure / rollback reflection
  - Coverage across core L6 competencies

Uses Python 3 standard library only (zero external dependencies).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

REQUIRED_COMPETENCIES = (
    "org_influence",
    "executive_disagreement",
    "ambiguity_framing",
    "high_stakes_failure",
    "multiplier_effect",
    "strategic_no",
)

METRIC_NUMBER_RE = re.compile(r"\d+")


@dataclass
class StoryEvaluation:
    story_id: str
    title: str
    score: int
    max_score: int
    level_signal: str
    passed_checks: list[str] = field(default_factory=list)
    gaps: list[str] = field(default_factory=list)
    competencies: list[str] = field(default_factory=list)


@dataclass
class BankReport:
    story_count: int
    average_score: float
    overall_ready: bool
    covered_competencies: list[str]
    missing_competencies: list[str]
    story_evaluations: list[StoryEvaluation]
    bank_gaps: list[str]


def _non_empty_str(value: Any, min_len: int = 15) -> bool:
    return isinstance(value, str) and len(value.strip()) >= min_len


def evaluate_story(story: dict[str, Any], index: int) -> StoryEvaluation:
    story_id = str(story.get("id") or f"story-{index + 1}")
    title = str(story.get("title") or "Untitled Story")

    score = 0
    max_score = 100
    passed: list[str] = []
    gaps: list[str] = []

    # 1. Scope breadth (20 pts)
    teams_involved = story.get("teams_involved", 0)
    if isinstance(teams_involved, int) and not isinstance(teams_involved, bool) and teams_involved >= 2:
        score += 20
        passed.append(f"Multi-team scope ({teams_involved} teams)")
    else:
        gaps.append(
            "Scope too narrow for L6: set 'teams_involved' >= 2 to demonstrate cross-team or org-wide impact."
        )

    # 2. Quantified impact (20 pts)
    metrics = story.get("metrics")
    quantified = (
        [m for m in metrics if isinstance(m, str) and METRIC_NUMBER_RE.search(m)]
        if isinstance(metrics, list)
        else []
    )
    if len(quantified) >= 2:
        score += 20
        passed.append(f"Quantified impact ({len(quantified)} concrete metrics)")
    elif len(quantified) == 1:
        score += 10
        passed.append("Partial quantified impact (1 metric)")
        gaps.append(
            "Add at least one more quantified before/after metric (latency, incident count, velocity, or infra %)."
        )
    else:
        gaps.append(
            "Missing quantified impact: add at least 2 concrete numeric before/after metrics in 'metrics'."
        )

    # 3. Explicit alternatives & trade-offs (20 pts)
    alternatives = story.get("alternatives_considered")
    valid_alts = (
        [a for a in alternatives if _non_empty_str(a, min_len=8)]
        if isinstance(alternatives, list)
        else []
    )
    rationale_ok = _non_empty_str(story.get("tradeoff_rationale"), min_len=25)
    if len(valid_alts) >= 2 and rationale_ok:
        score += 20
        passed.append(f"Explicit trade-offs ({len(valid_alts)} alternatives + rationale)")
    elif len(valid_alts) >= 1 and rationale_ok:
        score += 10
        gaps.append("Include at least 2 distinct alternatives in 'alternatives_considered' to show Staff judgment.")
    else:
        gaps.append(
            "Weak trade-off framing: provide >= 2 alternatives in 'alternatives_considered' and a clear 'tradeoff_rationale'."
        )

    # 4. Cross-team alignment / influence without authority (20 pts)
    alignment = story.get("alignment_actions")
    valid_alignment = (
        [a for a in alignment if _non_empty_str(a, min_len=12)]
        if isinstance(alignment, list)
        else []
    )
    if len(valid_alignment) >= 2:
        score += 20
        passed.append(f"Cross-team alignment ({len(valid_alignment)} influence actions)")
    elif len(valid_alignment) == 1:
        score += 10
        gaps.append("Add a second concrete alignment/influence action (RFC review, spike, stakeholder negotiation).")
    else:
        gaps.append(
            "Missing influence signal: list concrete alignment actions in 'alignment_actions' (not just coding tasks)."
        )

    # 5. Failure / rollback reflection (20 pts)
    reflection = story.get("rollback_or_failure_reflection")
    if _non_empty_str(reflection, min_len=25):
        score += 20
        passed.append("Failure/rollback reflection included")
    else:
        gaps.append(
            "Missing reflection: document what broke, rollback triggers, or what you would change in 'rollback_or_failure_reflection'."
        )

    # Competencies claimed
    raw_comps = story.get("competencies")
    competencies = (
        [c for c in raw_comps if isinstance(c, str) and c in REQUIRED_COMPETENCIES]
        if isinstance(raw_comps, list)
        else []
    )
    if not competencies:
        gaps.append(
            f"No recognized L6 competencies tagged. Use values from: {', '.join(REQUIRED_COMPETENCIES)}."
        )

    if score >= 85:
        level_signal = "Staff (L6) Ready"
    elif score >= 65:
        level_signal = "Borderline Senior/Staff (Needs Tightening)"
    else:
        level_signal = "Senior (L5) or Below"

    return StoryEvaluation(
        story_id=story_id,
        title=title,
        score=score,
        max_score=max_score,
        level_signal=level_signal,
        passed_checks=passed,
        gaps=gaps,
        competencies=competencies,
    )


def evaluate_bank(data: dict[str, Any], min_score: int = 80) -> BankReport:
    stories = data.get("stories")
    if not isinstance(stories, list) or len(stories) == 0:
        raise ValueError("Input JSON must contain a non-empty 'stories' array.")

    evaluations: list[StoryEvaluation] = []
    covered_set: set[str] = set()

    for idx, item in enumerate(stories):
        if not isinstance(item, dict):
            raise ValueError(f"Story at index {idx} must be a JSON object.")
        ev = evaluate_story(item, idx)
        evaluations.append(ev)
        if ev.score >= 70:
            covered_set.update(ev.competencies)

    avg_score = round(sum(e.score for e in evaluations) / len(evaluations), 1)
    covered = [c for c in REQUIRED_COMPETENCIES if c in covered_set]
    missing = [c for c in REQUIRED_COMPETENCIES if c not in covered_set]

    bank_gaps: list[str] = []
    if len(evaluations) < 4:
        bank_gaps.append(
            f"Story bank has {len(evaluations)} stories; recommend at least 4 distinct L6 stories to avoid repeating examples."
        )
    if missing:
        bank_gaps.append(
            f"Uncovered L6 competencies (need a story scoring >= 70): {', '.join(missing)}"
        )
    if avg_score < min_score:
        bank_gaps.append(
            f"Average story score ({avg_score}) is below target threshold ({min_score})."
        )

    overall_ready = len(bank_gaps) == 0 and all(e.score >= 70 for e in evaluations)

    return BankReport(
        story_count=len(evaluations),
        average_score=avg_score,
        overall_ready=overall_ready,
        covered_competencies=covered,
        missing_competencies=missing,
        story_evaluations=evaluations,
        bank_gaps=bank_gaps,
    )


def format_text_report(report: BankReport) -> str:
    lines: list[str] = []
    status = "READY FOR L6 LOOP" if report.overall_ready else "NOT YET L6 READY (GAPS FOUND)"
    lines.append("=" * 68)
    lines.append(f"STAFF INTERVIEW STORY BANK READINESS: {status}")
    lines.append("=" * 68)
    lines.append(f"Stories evaluated : {report.story_count}")
    lines.append(f"Average score     : {report.average_score} / 100")
    lines.append(
        f"Competency coverage: {len(report.covered_competencies)} / {len(REQUIRED_COMPETENCIES)}"
    )
    if report.missing_competencies:
        lines.append(f"Missing signals   : {', '.join(report.missing_competencies)}")
    lines.append("")

    for ev in report.story_evaluations:
        lines.append(f"[{ev.score:3d}/100] {ev.story_id}: {ev.title}")
        lines.append(f"          Signal: {ev.level_signal}")
        if ev.competencies:
            lines.append(f"          Tags  : {', '.join(ev.competencies)}")
        for gap in ev.gaps:
            lines.append(f"          - GAP : {gap}")
        lines.append("")

    if report.bank_gaps:
        lines.append("BANK-LEVEL ACTION ITEMS:")
        for item in report.bank_gaps:
            lines.append(f"  * {item}")
    else:
        lines.append("All stories and L6 competency signals meet the readiness bar.")

    return "\n".join(lines)


def report_to_dict(report: BankReport) -> dict[str, Any]:
    return {
        "story_count": report.story_count,
        "average_score": report.average_score,
        "overall_ready": report.overall_ready,
        "covered_competencies": report.covered_competencies,
        "missing_competencies": report.missing_competencies,
        "bank_gaps": report.bank_gaps,
        "stories": [
            {
                "id": e.story_id,
                "title": e.title,
                "score": e.score,
                "max_score": e.max_score,
                "level_signal": e.level_signal,
                "competencies": e.competencies,
                "passed_checks": e.passed_checks,
                "gaps": e.gaps,
            }
            for e in report.story_evaluations
        ],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Score a Staff (L6) behavioral interview story bank against Staff-level signals."
    )
    parser.add_argument("input_file", type=Path, help="Path to JSON story bank file.")
    parser.add_argument(
        "--min-score",
        type=int,
        default=80,
        help="Minimum average story score required for readiness (default: 80).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="json_output",
        help="Emit structured JSON report instead of plain text.",
    )
    args = parser.parse_args(argv)

    if not args.input_file.exists():
        print(f"Error: file not found: {args.input_file}", file=sys.stderr)
        return 2

    try:
        raw = json.loads(args.input_file.read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            raise ValueError("Top-level JSON value must be an object containing 'stories'.")
        report = evaluate_bank(raw, min_score=args.min_score)
    except (json.JSONDecodeError, ValueError) as exc:
        print(f"Error: invalid story bank: {exc}", file=sys.stderr)
        return 2

    if args.json_output:
        print(json.dumps(report_to_dict(report), indent=2))
    else:
        print(format_text_report(report))

    return 0 if report.overall_ready else 1


if __name__ == "__main__":
    raise SystemExit(main())
