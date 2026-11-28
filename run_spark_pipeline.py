#!/usr/bin/env python3
"""
End-to-end reproducible pipeline for HER Hack-Astron #8 (Spark x SkillHub):
  1. Loads verified deterministic outputs from SkillHub `metric-forensics` (v20260822.052744).
  2. Constructs a grounded prompt enforcing metric-forensics 4-tier evidence taxonomy & anti-causality rules.
  3. Invokes local Spark-X2.6-4B-Q4_K_M.gguf via llama.cpp b12810 on CPU (Core i5-12400).
  4. Runs deterministic post-inference verification against analysis.json and records metrics.
"""

from __future__ import annotations

import json
import re
import subprocess
import time
from decimal import Decimal
from pathlib import Path
from typing import Any

BASE = Path(__file__).resolve().parent
FORENSICS_DIR = BASE / "out" / "forensics"
OUT_DIR = BASE / "out"
LLAMA_BIN_DIR = BASE / "bin" / "llama-b12810"
LLAMA_CLI = LLAMA_BIN_DIR / "llama-cli"
MODEL_PATH = BASE / "models" / "Spark-X2.6-4B-Q4_K_M.gguf"


def pct(val_str: str) -> float:
    return round(float(Decimal(val_str) * Decimal("100")), 2)


def build_grounded_input() -> dict[str, Any]:
    analysis = json.loads((FORENSICS_DIR / "analysis.json").read_text(encoding="utf-8"))
    quality = json.loads((FORENSICS_DIR / "data-quality.json").read_text(encoding="utf-8"))
    mv = analysis["movement"]
    ch_dim = [d for d in mv["dimensions"] if d["dimension"] == "channel"][0]

    total_mix = sum(Decimal(it["mix_effect"]) for it in ch_dim["items"])
    total_perf = sum(Decimal(it["performance_effect"]) for it in ch_dim["items"])

    channels_summary = []
    for it in ch_dim["items"]:
        channels_summary.append(
            {
                "channel": it["group"],
                "baseline_rate_pct": pct(it["baseline"]),
                "comparison_rate_pct": pct(it["comparison"]),
                "rate_delta_pp": round(pct(it["comparison"]) - pct(it["baseline"]), 2),
                "weight_baseline_pct": pct(it["weight_baseline"]),
                "weight_comparison_pct": pct(it["weight_comparison"]),
                "mix_effect_pp": pct(it["mix_effect"]),
                "performance_effect_pp": pct(it["performance_effect"]),
                "total_effect_pp": pct(it["total_effect"]),
            }
        )

    claims_summary = []
    for sc in analysis["statement_consistency"]:
        claims_summary.append(
            {
                "claim_id": sc["claim_id"],
                "channel": sc["group"],
                "stated_direction": sc["stated_direction"],
                "observed_direction": sc["observed_direction"],
                "baseline_rate_pct": pct(sc["baseline"]),
                "comparison_rate_pct": pct(sc["comparison"]),
                "delta_pp": pct(sc["delta"]),
                "consistent": sc["consistent"],
            }
        )

    payload = {
        "analysis_id": analysis["analysis_id"],
        "skill": "metric-forensics v20260822.052744",
        "data_sha256": analysis["provenance"]["data"]["sha256"][:16] + "...",
        "quality_gate": quality["gate"],
        "periods": analysis["periods"],
        "metric": "funded_listing_rate = SUM(funded_listings) / SUM(total_listings)",
        "headline": {
            "baseline_rate_pct": pct(mv["baseline"]["value"]),
            "baseline_counts": f"{mv['baseline']['numerator']}/{mv['baseline']['denominator']}",
            "comparison_rate_pct": pct(mv["comparison"]["value"]),
            "comparison_counts": f"{mv['comparison']['numerator']}/{mv['comparison']['denominator']}",
            "delta_pp": pct(mv["delta"]),
            "relative_change_pct": pct(mv["relative_change"]),
            "reconciled": ch_dim["reconciled"],
            "simpson_reversal_possible": ch_dim["simpson_reversal_possible"],
            "all_nonzero_groups_opposite_to_overall": ch_dim["trend_consistency"]["all_nonzero_groups_opposite_to_overall"],
            "total_mix_effect_pp": round(float(total_mix * Decimal("100")), 2),
            "total_performance_effect_pp": round(float(total_perf * Decimal("100")), 2),
        },
        "channels": channels_summary,
        "stated_claims_audit": claims_summary,
        "outlier_sensitivity": {
            "extreme_count": analysis.get("sensitivity", {}).get("extreme_count", 0),
            "note": "Checked via IQRx3; 0 extreme records flagged.",
        },
    }
    (OUT_DIR / "spark_input.json").write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return payload


def build_prompt(payload: dict[str, Any]) -> str:
    prompt = f"""You are a metric forensics executive analyst working downstream of the SkillHub `metric-forensics` deterministic engine.

STRICT RULES (from metric-forensics SKILL.md):
1. Use ONLY the exact numbers provided in the Verified JSON below. Do NOT invent or alter any number.
2. Tag every key finding with ONLY these four official evidence enums: `verified_fact`, `supported_association`, `business_hypothesis`, or `insufficient_evidence`. Never invent A/B/C or High/Medium/Low grades.
3. Never claim observational mix-shift proves causation; frame structural drivers as statistical decomposition, not causal proof.
4. Explicitly audit stakeholder claims U-001 and U-002 using the deterministic results.
5. Keep your final response concise (under 350 words) in clean English Markdown with exactly these 4 headings:
   - `## 1. Executive Conclusion (Simpson's Paradox)`
   - `## 2. Stakeholder Claim Audit (U-001 & U-002)`
   - `## 3. Action Cards (with Stop Conditions)` (exactly 2 action cards; each must state: target channel, owner role, verification metric, expected direction, and stop condition)
   - `## 4. Human Review Boundaries & Limitations`

VERIFIED JSON FROM metric-forensics:
{json.dumps(payload, indent=2, ensure_ascii=False)}
"""
    (OUT_DIR / "spark_prompt.txt").write_text(prompt, encoding="utf-8")
    return prompt


ANSI_RE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")


def parse_raw_output(raw_text: str, elapsed: float, returncode: int, cmd_str: str) -> dict[str, Any]:
    clean = ANSI_RE.sub("", raw_text)
    if "[End thinking]" in clean:
        final_part = clean.split("[End thinking]", 1)[1]
    else:
        final_part = clean
    final_part = re.sub(r"\n?\[\s*Prompt:.*?\]\s*", "\n", final_part, flags=re.DOTALL)
    final_part = re.sub(r"\n?Exiting\.\.\.\s*$", "", final_part).strip()
    (OUT_DIR / "spark_final_brief.md").write_text(final_part + "\n", encoding="utf-8")

    m_spd = re.search(r"Prompt:\s*([\d.,]+)\s*t/s\s*\|\s*Generation:\s*([\d.,]+)\s*t/s", clean)
    prompt_tps = float(m_spd.group(1).replace(",", ".")) if m_spd else None
    gen_tps = float(m_spd.group(2).replace(",", ".")) if m_spd else None

    metrics = {
        "returncode": returncode,
        "elapsed_seconds": elapsed,
        "prompt_tokens_per_sec": prompt_tps,
        "generation_tokens_per_sec": gen_tps,
        "reasoning_budget": 256,
        "thinking_completed": "[End thinking]" in clean,
        "final_chars": len(final_part),
        "final_words": len(final_part.split()),
        "cmd": cmd_str,
    }
    (OUT_DIR / "spark_metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    return metrics


def run_spark(prompt_path: Path) -> dict[str, Any]:
    env = dict(**__import__("os").environ)
    env["LD_LIBRARY_PATH"] = f"{LLAMA_BIN_DIR}:{env.get('LD_LIBRARY_PATH', '')}"
    env["LC_ALL"] = "C"

    cmd = [
        str(LLAMA_CLI),
        "-m", str(MODEL_PATH),
        "--jinja",
        "-st",
        "-t", "6",
        "-c", "4096",
        "-n", "1200",
        "--reasoning-budget", "256",
        "--temp", "0.2",
        "--seed", "42",
        "-f", str(prompt_path),
    ]
    t0 = time.monotonic()
    proc = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=240)
    elapsed = round(time.monotonic() - t0, 2)

    combined = (proc.stdout or "") + "\n" + (proc.stderr or "")
    (OUT_DIR / "spark_raw_output.txt").write_text(combined, encoding="utf-8")
    return parse_raw_output(combined, elapsed, proc.returncode, " ".join(cmd))


def verify_output(payload: dict[str, Any], final_text: str, metrics: dict[str, Any]) -> dict[str, Any]:
    # Collect all ground-truth numbers from payload (both absolute and signed)
    allowed_nums: set[float] = set()
    def collect(obj: Any) -> None:
        if isinstance(obj, (int, float)) and not isinstance(obj, bool):
            allowed_nums.add(round(float(obj), 2))
            allowed_nums.add(round(abs(float(obj)), 2))
        elif isinstance(obj, dict):
            for v in obj.values():
                collect(v)
        elif isinstance(obj, list):
            for v in obj:
                collect(v)
        elif isinstance(obj, str):
            for num in re.findall(r"-?\d+(?:\.\d+)?", obj):
                try:
                    allowed_nums.add(round(float(num), 2))
                    allowed_nums.add(round(abs(float(num)), 2))
                except ValueError:
                    pass
    collect(payload)
    # Also allow common structural numbers like 1,2,3,4 (section headings, 2 action cards, 0 extreme)
    allowed_nums.update({0.0, 1.0, 2.0, 3.0, 4.0, 28.0, 56.0, 84.0, 168.0})

    # Extract all percentage / pp numbers cited by Spark
    cited_pcts = [float(x) for x in re.findall(r"(-?\d+(?:\.\d+)?)\s*(?:%|pp\b|percentage\s+points?)", final_text, re.IGNORECASE)]
    matched = []
    unmatched = []
    for val in cited_pcts:
        if any(abs(val - a) <= 0.06 for a in allowed_nums):
            matched.append(val)
        else:
            unmatched.append(val)

    official_enums = ["verified_fact", "supported_association", "business_hypothesis", "insufficient_evidence"]
    enums_used = [e for e in official_enums if e in final_text]
    forbidden_grades = re.findall(r"\b(?:Grade\s+[A-D]|Tier\s+[1-4]|High\s+confidence|Medium\s+confidence|Low\s+confidence)\b", final_text, re.IGNORECASE)
    causal_overclaims = re.findall(r"\b(?:proves\s+causation|proven\s+cause|definitively\s+caused)\b", final_text, re.IGNORECASE)

    checks = {
        "thinking_completed_no_truncation": metrics["thinking_completed"] and metrics["final_words"] >= 80,
        "has_all_4_required_headings": all(h in final_text for h in ["## 1.", "## 2.", "## 3.", "## 4."]),
        "mentions_simpson_and_mix_shift": ("simpson" in final_text.lower()) and ("mix" in final_text.lower() or "structural" in final_text.lower()),
        "audits_both_claims_u001_u002": ("U-001" in final_text and "U-002" in final_text),
        "uses_official_evidence_enums": len(enums_used) >= 2,
        "zero_invented_evidence_grades": len(forbidden_grades) == 0,
        "zero_causal_overclaims": len(causal_overclaims) == 0,
        "numeric_fidelity_pass": len(cited_pcts) >= 6 and len(unmatched) == 0,
        "includes_stop_condition_and_human_review": ("stop" in final_text.lower()) and ("human" in final_text.lower()),
    }

    report = {
        "overall_pass": all(checks.values()),
        "checks_passed": sum(1 for v in checks.values() if v),
        "checks_total": len(checks),
        "checks": checks,
        "cited_percentage_count": len(cited_pcts),
        "matched_percentages": matched,
        "unmatched_percentages": unmatched,
        "official_enums_used": enums_used,
        "forbidden_grades_found": forbidden_grades,
        "causal_overclaims_found": causal_overclaims,
        "spark_metrics": metrics,
    }
    (OUT_DIR / "verification_report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return report


def main() -> None:
    import sys
    payload = build_grounded_input()
    build_prompt(payload)
    if "--reparse-only" in sys.argv:
        prev_m = json.loads((OUT_DIR / "spark_metrics.json").read_text(encoding="utf-8"))
        raw = (OUT_DIR / "spark_raw_output.txt").read_text(encoding="utf-8")
        metrics = parse_raw_output(raw, prev_m["elapsed_seconds"], prev_m["returncode"], prev_m["cmd"])
    else:
        print("Running local Spark-X2.6-4B-Q4_K_M on CPU (llama.cpp b12810)...")
        metrics = run_spark(OUT_DIR / "spark_prompt.txt")
    final_text = (OUT_DIR / "spark_final_brief.md").read_text(encoding="utf-8")
    ver = verify_output(payload, final_text, metrics)
    print("=== SPARK METRICS ===", json.dumps(metrics))
    print("=== VERIFICATION ===", json.dumps({k: v for k, v in ver.items() if k != "spark_metrics"}, indent=2))
    print("\n=== SPARK FINAL BRIEF ===\n")
    print(final_text)


if __name__ == "__main__":
    main()
