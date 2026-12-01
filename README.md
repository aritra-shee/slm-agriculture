# Promact Agriculture SLM

Build and evaluate a small, grounded agriculture assistant for Gujarati, Hindi, Marathi, and Roman-script queries. Target constraints: model size `<=1.5B` parameters (or `<=3B` with QLoRA), `4/8-bit` inference, `<=8 GB VRAM`, and `₹0` free compute spend.

## Current Repository Status

- `baseline.py`: Dependency-free rule-based parser (`parser` mode) and extractive, snippet-only QA baseline (`qa` mode) with safety abstention referring to KVK / Kisan Call Centre.
- `dedup_check.py`: Normalized text deduplication and split overlap checker for JSONL files.
- `sample_parser.jsonl`, `sample_qa.jsonl`, `parser_eval.jsonl`, `qa_eval.jsonl`: Sample and evaluation JSONL files (including native/Roman queries and adversarial/safety QA cases).
- `data/README.md`: Public data provenance log template, KCC deduplication steps, and zero train/test overlap rules.
- `eval_report.md`: Baseline comparison table and hardware/VRAM/runtime/spend log (unrun model baselines are explicitly marked as `not performed` rather than fabricated or paid for).
- `ai_tool_log.md`: Log of AI tools used, dates, purposes, and generated/modified files.

## Run Commands

Requires Python 3.10+; no third-party packages required for `baseline.py` or `dedup_check.py`.

```bash
python3 baseline.py parser parser_eval.jsonl > parser_preds.jsonl
python3 baseline.py qa qa_eval.jsonl > qa_preds.jsonl
python3 dedup_check.py parser_eval.jsonl qa_eval.jsonl
