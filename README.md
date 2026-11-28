# Audited Micro-Bounty Radar (`Spark-X2.6-4B` × SkillHub `metric-forensics`)

Reproducible entry for **HER Hack-Astron #8 | Spark × SkillHub Agent Skills Challenge**.

Demonstrates an end-to-end, offline CPU pipeline combining:
- **SkillHub skill:** [`metric-forensics`](https://skill.xfyun.cn/space/global/metric-forensics) (`v20260822.052744`, verdict `clean`) for deterministic Simpson's Paradox decomposition, SHA-256 provenance, and stakeholder claim auditing (`U-001`, `U-002`).
- **Local LLM step:** [`XHToken/Spark-X2.6-4B`](https://huggingface.co/XHToken/Spark-X2.6-4B) via [`bartowski/Spark-X2.6-4B-GGUF`](https://huggingface.co/bartowski/Spark-X2.6-4B-GGUF) (`Q4_K_M`, 2.62 GB) running on `llama.cpp b12810` on an Intel Core i5-12400 CPU (**92.1 tok/s prompt / 12.9 tok/s generation**).
- **Automated post-inference verifier + human review:** `9/9` automated numeric & schema checks pass (`14/14` cited percentages match `analysis.json` with zero hallucinations), while human review catches a subtle business-direction inversion in the 4B model's Action Cards.

## Illustrated Walkthrough

### Step 1 — Real Input & Simpson's Paradox Mix Shift
![Step 1](out/figures/01_input_and_simpson_mixshift.png)

### Step 2 — SkillHub `metric-forensics` Execution & Claim Audit
![Step 2](out/figures/02_skill_and_command_execution.png)

### Step 3 — Local Spark-X2.6-4B CPU Prompt & Raw Output
![Step 3](out/figures/03_spark_prompt_and_raw_output.png)

### Step 4 — Automated Verification Scorecard & Honest Failure Analysis
![Step 4](out/figures/04_verification_and_limitations.png)

## Quick Reproduction

```bash
# 1. Fetch official SkillHub `metric-forensics` package (v20260822.052744)
mkdir -p skills/metric-forensics bin models
curl -sL "https://skill.xfyun.cn/api/v1/download?slug=metric-forensics" -o metric-forensics.zip
unzip -q metric-forensics.zip -d skills/metric-forensics

# 2. Fetch llama.cpp Ubuntu x64 CPU binary (b12810) and Spark-X2.6-4B Q4_K_M GGUF (2.62 GB)
curl -sL "https://github.com/ggml-org/llama.cpp/releases/download/b12810/llama-b12810-bin-ubuntu-x64.tar.gz" | tar -xz -C bin/
curl -L -C - "https://huggingface.co/bartowski/Spark-X2.6-4B-GGUF/resolve/main/Spark-X2.6-4B-Q4_K_M.gguf" -o models/Spark-X2.6-4B-Q4_K_M.gguf

# 3. Generate dataset + run mandatory metric-forensics engine & validator
python3 generate_case.py
python3 -B skills/metric-forensics/scripts/run_analysis.py data/bounty_funnel.csv data/config.json --output-dir out/forensics
python3 -B skills/metric-forensics/scripts/validate_result.py out/forensics/analysis.json

# 4. Run local Spark-X2.6-4B inference + automated verifier + render 4 PNG figures
python3 run_spark_pipeline.py
python3 generate_figures.py
```
