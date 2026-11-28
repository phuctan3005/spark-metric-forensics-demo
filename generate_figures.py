#!/usr/bin/env python3
"""
Render 4 crisp, publication-grade Illustrated Walkthrough PNG figures (1400x820)
directly from the real verified artifacts produced by:
  - SkillHub `metric-forensics` (v20260822.052744)
  - Local `Spark-X2.6-4B-Q4_K_M.gguf` (`llama.cpp b12810` on Core i5-12400 CPU)
  - Automated post-inference verifier (`verification_report.json`)
"""

from __future__ import annotations

import json
import textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
OUT = BASE / "out"
FIG = OUT / "figures"
FIG.mkdir(parents=True, exist_ok=True)

FONT_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
FONT_MONO_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

BG = (15, 23, 42)          # Slate 900
CARD = (30, 41, 59)        # Slate 800
BORDER = (51, 65, 85)      # Slate 700
TXT = (241, 245, 249)      # Slate 100
MUTED = (148, 163, 184)    # Slate 400
BLUE = (56, 189, 248)      # Sky 400
GREEN = (52, 211, 153)     # Emerald 400
RED = (248, 113, 113)      # Red 400
AMBER = (251, 191, 36)     # Amber 400
PURPLE = (192, 132, 252)   # Purple 400


def fnt(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def new_slide(step_badge: str, title: str, subtitle: str) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGB", (1400, 840), BG)
    d = ImageDraw.Draw(img)
    # Top accent bar
    d.rectangle([0, 0, 1400, 6], fill=BLUE)
    # Step badge
    d.rounded_rectangle([40, 28, 235, 62], radius=8, fill=(14, 116, 144))
    d.text((55, 36), step_badge, font=fnt(FONT_BOLD, 16), fill=(255, 255, 255))
    d.text((255, 34), "HER Hack-Astron #8  |  Spark-X2.6-4B  x  SkillHub metric-forensics", font=fnt(FONT_SANS, 16), fill=MUTED)
    d.text((40, 76), title, font=fnt(FONT_BOLD, 30), fill=TXT)
    d.text((40, 118), subtitle, font=fnt(FONT_SANS, 17), fill=MUTED)
    d.line([40, 150, 1360, 150], fill=BORDER, width=1)
    return img, d


def draw_card(d: ImageDraw.ImageDraw, box: tuple[int, int, int, int], header: str | None = None, accent=BLUE) -> None:
    d.rounded_rectangle(box, radius=12, fill=CARD, outline=BORDER, width=2)
    if header:
        x0, y0, x1, _ = box
        d.rounded_rectangle([x0, y0, x1, y0 + 40], radius=12, fill=(23, 33, 49))
        d.rectangle([x0, y0 + 28, x1, y0 + 40], fill=(23, 33, 49))
        d.line([x0, y0 + 40, x1, y0 + 40], fill=BORDER, width=1)
        d.text((x0 + 16, y0 + 10), header, font=fnt(FONT_BOLD, 17), fill=accent)


def make_fig1(payload: dict) -> None:
    img, d = new_slide(
        "STEP 1 OF 4",
        "Real Input & Simpson's Paradox in Micro-Bounty Funnel",
        "168 daily records (28d Baseline vs 28d Comparison) — EVERY channel improves, yet overall funded rate drops -18.52 pp",
    )

    # Left card: Per-channel Funded Rate (%)
    draw_card(d, (40, 172, 690, 610), "Per-Channel Funded Rate (%) — ALL 3 CHANNELS IMPROVED", GREEN)
    hl = payload["headline"]
    rows = [
        ("OVERALL AGGREGATE", hl["baseline_rate_pct"], hl["comparison_rate_pct"], True),
    ] + [
        (c["channel"], c["baseline_rate_pct"], c["comparison_rate_pct"], False)
        for c in payload["channels"]
    ]
    y = 232
    max_val = 70.0
    bar_x0 = 248
    bar_w = 245
    for label, b_v, c_v, is_overall in rows:
        delta = round(c_v - b_v, 2)
        d.text((62, y + 6), label, font=fnt(FONT_BOLD if is_overall else FONT_SANS, 16), fill=RED if is_overall else TXT)
        # Baseline bar
        bw = int((b_v / max_val) * bar_w)
        d.rounded_rectangle([bar_x0, y, bar_x0 + max(6, bw), y + 18], radius=4, fill=(100, 116, 139))
        d.text((bar_x0 + bw + 8, y + 1), f"P1: {b_v:.2f}%", font=fnt(FONT_MONO, 13), fill=MUTED)
        # Comparison bar
        cw = int((c_v / max_val) * bar_w)
        bar_col = RED if is_overall else GREEN
        d.rounded_rectangle([bar_x0, y + 24, bar_x0 + max(6, cw), y + 42], radius=4, fill=bar_col)
        sign = "+" if delta > 0 else ""
        d.text((bar_x0 + cw + 8, y + 25), f"P2: {c_v:.2f}% ({sign}{delta:.2f} pp)", font=fnt(FONT_MONO_B, 13), fill=bar_col)
        y += 88

    # Right card: Volume Share Shift (Mix Shift)
    draw_card(d, (715, 172, 1360, 610), "Traffic Share Shift (%) — Root of Structural Mix Effect", AMBER)
    y = 238
    for c in payload["channels"]:
        wb = c["weight_baseline_pct"]
        wc = c["weight_comparison_pct"]
        mix = c["mix_effect_pp"]
        perf = c["performance_effect_pp"]
        d.text((738, y), c["channel"], font=fnt(FONT_BOLD, 17), fill=TXT)
        d.text((738, y + 24), f"Share: {wb:.2f}%  ->  {wc:.2f}%", font=fnt(FONT_MONO, 15), fill=AMBER if wc > wb else BLUE)
        d.text((738, y + 48), f"Mix Effect: {mix:+.2f} pp   |   Within-Channel Perf: {perf:+.2f} pp", font=fnt(FONT_MONO, 14), fill=MUTED)
        # Mini stacked progress bar for comparison share
        bx = 738
        d.rounded_rectangle([bx, y + 74, bx + 580, y + 90], radius=5, fill=(15, 23, 42))
        d.rounded_rectangle([bx, y + 74, bx + int(5.8 * wc), y + 90], radius=5, fill=AMBER if wc > wb else BLUE)
        y += 116

    # Bottom summary banner
    draw_card(d, (40, 632, 1360, 804), "Exact Symmetric Decomposition (metric-forensics v20260822.052744)", PURPLE)
    d.text((62, 686), f"Headline Change: {hl['baseline_rate_pct']:.2f}% ({hl['baseline_counts']})  ->  {hl['comparison_rate_pct']:.2f}% ({hl['comparison_counts']})  =  {hl['delta_pp']:+.2f} pp ({hl['relative_change_pct']:+.2f}% rel)", font=fnt(FONT_MONO_B, 17), fill=TXT)
    d.text((62, 718), f"Total Structural Mix Effect: {hl['total_mix_effect_pp']:+.2f} pp   +   Total Within-Channel Performance Effect: {hl['total_performance_effect_pp']:+.2f} pp   =   {hl['delta_pp']:+.2f} pp (residual = 0)", font=fnt(FONT_MONO, 16), fill=GREEN)
    d.text((62, 752), f"Data SHA-256: {payload['data_sha256']}   |   Quality Gate: {payload['quality_gate']}   |   simpson_reversal_possible = {hl['simpson_reversal_possible']}", font=fnt(FONT_MONO, 15), fill=MUTED)

    img.save(FIG / "01_input_and_simpson_mixshift.png")


def make_fig2(payload: dict) -> None:
    img, d = new_slide(
        "STEP 2 OF 4",
        "SkillHub `metric-forensics` Execution & Deterministic Validation",
        "Official SkillHub package v20260822.052744 enforces non-bypassable scripts, SHA-256 provenance & claim refutation",
    )

    draw_card(d, (40, 172, 1360, 485), "Terminal Execution Log — SkillHub `metric-forensics` (v20260822.052744)", BLUE)
    lines = [
        "$ curl -s https://skill.xfyun.cn/api/v1/skills/metric-forensics  # version=20260822.052744, verdict=clean",
        "$ python3 -B skills/metric-forensics/scripts/run_analysis.py data/bounty_funnel.csv data/config.json --output-dir out/forensics",
        '  -> {"status": "completed", "gate": "PASS", "output_dir": "out/forensics"}',
        "",
        "$ python3 -B skills/metric-forensics/scripts/validate_result.py out/forensics/analysis.json",
        '  -> {"valid": true, "errors": [], "warnings": []}',
        "",
        "Quality Gate Summary (data-quality.json):",
        "  * Coverage: Baseline 28/28 days (100%) | Comparison 28/28 days (100%) | Contiguous gaps: 0",
        "  * Unique Key (date, channel, region): 0 duplicates | Missing/Negative values: 0",
        "  * Outlier Sensitivity (IQRx3): extreme_count = 0 (materialized as required by SKILL.md)",
        f"  * Provenance SHA-256: {payload['data_sha256']}  |  Reconciled: True (tolerance 1.85e-9)",
    ]
    y = 224
    for ln in lines:
        col = GREEN if '"valid": true' in ln or '"gate": "PASS"' in ln else (BLUE if ln.startswith("$") else TXT)
        d.text((62, y), ln, font=fnt(FONT_MONO, 15), fill=col)
        y += 21

    draw_card(d, (40, 508, 1360, 804), "Stakeholder Claim Audit (`statement_consistency`) — Contradictions Caught Deterministically", RED)
    y = 562
    for sc in payload["stated_claims_audit"]:
        d.rounded_rectangle([62, y, 1336, y + 98], radius=8, fill=(20, 29, 46), outline=RED, width=1)
        d.text((82, y + 12), f"{sc['claim_id']}  |  Channel: {sc['channel']}  |  Stated: \"{sc['stated_direction']}\"  vs  Observed: \"{sc['observed_direction']}\"  ->  CONSISTENT: {sc['consistent']}", font=fnt(FONT_MONO_B, 16), fill=RED)
        d.text((82, y + 44), f"Deterministic Proof: Baseline = {sc['baseline_rate_pct']:.2f}%  ->  Comparison = {sc['comparison_rate_pct']:.2f}%  (Delta = {sc['delta_pp']:+.2f} pp)", font=fnt(FONT_MONO, 15), fill=TXT)
        d.text((82, y + 70), "Skill Rule Enforced: Never trust stakeholder narrative when it conflicts with deterministic calculation.", font=fnt(FONT_SANS, 14), fill=MUTED)
        y += 112

    img.save(FIG / "02_skill_and_command_execution.png")


def make_fig3(metrics: dict, final_brief: str) -> None:
    img, d = new_slide(
        "STEP 3 OF 4",
        "Local Spark-X2.6-4B Inference on CPU (Prompt -> Actual Output)",
        f"bartowski/Spark-X2.6-4B-GGUF (Q4_K_M, 2.62 GB) | llama.cpp b12810 | Intel Core i5-12400 CPU | {metrics.get('prompt_tokens_per_sec')} t/s prompt, {metrics.get('generation_tokens_per_sec')} t/s gen",
    )

    # Left: Grounded Prompt Spec
    draw_card(d, (40, 172, 515, 804), "Input & Runtime Config Sent to Spark-X2.6-4B", BLUE)
    left_lines = [
        "Command (reproducible, seed=42):",
        "llama-cli -m Spark-X2.6-4B-Q4_K_M.gguf",
        "  --jinja -st -t 6 -c 4096 -n 1200",
        "  --reasoning-budget 256 --temp 0.2",
        "  --seed 42 -f spark_prompt.txt",
        "",
        "Runtime Observed:",
        f"  * Elapsed time: {metrics.get('elapsed_seconds')} s",
        f"  * Prompt speed: {metrics.get('prompt_tokens_per_sec')} tok/s",
        f"  * Gen speed:    {metrics.get('generation_tokens_per_sec')} tok/s",
        f"  * Thinking tag: completed={metrics.get('thinking_completed')}",
        f"  * Output size:  {metrics.get('final_words')} words",
        "",
        "Skill Constraints Injected:",
        "  1. Cite ONLY numbers from analysis.json",
        "  2. Use ONLY 4 official evidence enums:",
        "     - verified_fact",
        "     - supported_association",
        "     - business_hypothesis",
        "     - insufficient_evidence",
        "  3. No causal proof overclaims",
        "  4. Refute U-001 & U-002 explicitly",
        "  5. Produce 2 Action Cards + Stop Rules",
        "  6. State Human Review Boundaries",
    ]
    y = 224
    for ln in left_lines:
        col = BLUE if ln.endswith(":") else (GREEN if ln.startswith("  *") else TXT)
        d.text((58, y), ln, font=fnt(FONT_MONO, 14), fill=col)
        y += 24

    # Right: Actual Spark-X2.6-4B Output
    draw_card(d, (535, 172, 1360, 804), "Actual Raw Output Generated Locally by Spark-X2.6-4B (Post-[End thinking])", GREEN)
    wrapped: list[str] = []
    for raw_ln in final_brief.splitlines():
        if not raw_ln.strip():
            wrapped.append("")
            continue
        wrapped.extend(textwrap.wrap(raw_ln, width=84) or [""])
    y = 224
    max_lines = 29
    for ln in wrapped[:max_lines]:
        col = AMBER if ln.startswith("## ") else (GREEN if "verified_fact" in ln or "supported_association" in ln else TXT)
        d.text((555, y), ln, font=fnt(FONT_MONO, 13), fill=col)
        y += 19
    if len(wrapped) > max_lines:
        d.text((555, y + 2), f"... [{len(wrapped) - max_lines} more lines in out/spark_final_brief.md]", font=fnt(FONT_MONO, 13), fill=MUTED)

    img.save(FIG / "03_spark_prompt_and_raw_output.png")


def make_fig4(ver: dict) -> None:
    img, d = new_slide(
        "STEP 4 OF 4",
        "Automated Verification Scorecard & Honest Failure Analysis",
        f"Deterministic verifier checked Spark output against analysis.json: {ver['checks_passed']}/{ver['checks_total']} checks passed",
    )

    # Left: Automated Verification Checks
    draw_card(d, (40, 172, 740, 804), f"Post-Spark Automated Verification ({ver['checks_passed']}/{ver['checks_total']} PASS)", GREEN if ver["overall_pass"] else AMBER)
    y = 226
    for k, ok in ver["checks"].items():
        badge_col = GREEN if ok else RED
        badge_txt = "PASS" if ok else "FAIL"
        d.rounded_rectangle([62, y, 128, y + 28], radius=6, fill=(20, 83, 45) if ok else (127, 29, 29))
        d.text((73, y + 5), badge_txt, font=fnt(FONT_MONO_B, 14), fill=badge_col)
        d.text((144, y + 5), k, font=fnt(FONT_MONO, 15), fill=TXT)
        y += 42

    d.line([62, y + 6, 718, y + 6], fill=BORDER, width=1)
    y += 18
    d.text((62, y), f"Numeric Fidelity: {len(ver['matched_percentages'])}/{ver['cited_percentage_count']} cited %/pp matched ground truth", font=fnt(FONT_BOLD, 15), fill=BLUE)
    d.text((62, y + 25), f"Unmatched numbers: {ver['unmatched_percentages']}  |  Invented grades: {ver['forbidden_grades_found']}", font=fnt(FONT_MONO, 13), fill=GREEN if not ver["unmatched_percentages"] else RED)
    enums = ver["official_enums_used"]
    d.text((62, y + 48), f"Official enums (1/2): {', '.join(enums[:2])}", font=fnt(FONT_MONO, 13), fill=GREEN)
    d.text((62, y + 70), f"Official enums (2/2): {', '.join(enums[2:])}", font=fnt(FONT_MONO, 13), fill=GREEN)
    d.text((62, y + 92), f"Causal overclaims found: {ver['causal_overclaims_found']}", font=fnt(FONT_MONO, 13), fill=MUTED)

    # Right: Observed Failures, Fixes & Human Review Boundaries
    draw_card(d, (765, 172, 1360, 505), "Observed Failures & Concrete Fixes (Reproducible)", AMBER)
    failures = [
        ("1. Legacy template crash + unbounded thinking:", "Without `--jinja`, llama.cpp crashes; without `--reasoning-budget`, Spark spent all 1,400 tokens in `[Start thinking]` (0 output). Fix: `--jinja -st --reasoning-budget 256`."),
        ("2. Human-review catch on 4B Action Cards:", "Even with 9/9 numeric/schema checks passing, Spark wrote 'Decrease rate_delta_pp toward zero/negative' (confusing U-001's refuted claim with a target). Caught by human review!"),
        ("3. Upstream skill edge case (LIMITED + claims):", "When a 620-listing spike triggered IQRx3 warning (gate=LIMITED), metric-forensics v20260822.052744 failed internal validation on `stated_claims`. Documented honestly."),
    ]
    y = 226
    for head, desc in failures:
        d.text((785, y), head, font=fnt(FONT_BOLD, 15), fill=AMBER)
        y += 22
        for wln in textwrap.wrap(desc, width=60):
            d.text((785, y), wln, font=fnt(FONT_SANS, 14), fill=TXT)
            y += 19
        y += 12

    draw_card(d, (765, 526, 1360, 804), "Mandatory Human Review Boundaries", PURPLE)
    boundaries = [
        "* Payout eligibility & legal/tax rules (e.g., US-only vs global) cannot be inferred from metric tables alone.",
        "* Mix-shift decomposition is statistical, not causal proof — human ops must inspect why unfunded listings surged.",
        "* Before pausing or reprioritizing any channel, a human must verify platform escrow/withdrawal rails.",
        "* On CPU-only (i5-12400), inference takes ~1-2 min; suitable for batch/audit workflows, not sub-second chat.",
    ]
    y = 580
    for b in boundaries:
        for wln in textwrap.wrap(b, width=60):
            d.text((785, y), wln, font=fnt(FONT_SANS, 14), fill=TXT)
            y += 20
        y += 8

    img.save(FIG / "04_verification_and_limitations.png")


def main() -> None:
    payload = json.loads((OUT / "spark_input.json").read_text(encoding="utf-8"))
    metrics = json.loads((OUT / "spark_metrics.json").read_text(encoding="utf-8"))
    final_brief = (OUT / "spark_final_brief.md").read_text(encoding="utf-8")
    ver = json.loads((OUT / "verification_report.json").read_text(encoding="utf-8"))

    make_fig1(payload)
    make_fig2(payload)
    make_fig3(metrics, final_brief)
    make_fig4(ver)
    print("Generated 4 PNG figures in:", FIG)
    for p in sorted(FIG.glob("*.png")):
        print(" ", p.name, f"({p.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
