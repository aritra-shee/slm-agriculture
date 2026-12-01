# Promact Agriculture SLM

Build and evaluate a small, grounded agriculture assistant for Gujarati, Hindi, Marathi, and Roman-script queries. Target: ≤1.5B parameters, or ≤3B with QLoRA; 4/8-bit; ≤8 GB VRAM; ₹0 compute spend.

**Current scope:** `baseline.py` is a dependency-free rule-based parser and extractive, snippet-only QA baseline. It is not a trained model. No data has been downloaded, and no model training or AI-assisted code generation has been run in this repository yet.

## Run

Python 3.10+; no third-party packages.

```bash
python baseline.py parser parser_eval.jsonl
python baseline.py qa qa_eval.jsonl
```

Parser JSONL rows require `query`; optional `script` (`native` or `roman`) and gold `crop`/`query_category` fields enable native-vs-Roman crop accuracy and category macro-F1. Output includes exactly `crop`, `query_category`, and `specific_entity`. Metrics are written to stderr.

QA rows use `query` and `snippet`; output is an extractive sentence of at most 80 words or a safe abstention referring users to KVK / Kisan Call Centre.

## Evaluation requirements

- Compare against three baselines: this non-model baseline, an untrained base model, and an untrained 7B–14B instruct model. Record model IDs, quantization, runtime, hardware/VRAM, and spend.
- Parser test sets must cover Hindi, Gujarati, Marathi, Roman script, typos, and code-switching. Report category macro-F1 and crop accuracy separately for native and Roman.
- QA must test snippet entailment, query-language match, ≤80 words, and safe abstention. Include 20–30 adversarial prompts covering unsupported requests and CIB chemicals, doses/PHI, veterinary/medical, and loans.
- Use public data only. Log source URL/citation, access date, license/terms, language, and transformations. Deduplicate KCC records and enforce zero train/test overlap, including normalized text and near-duplicates.
- Maintain an AI-tool usage log: tool, purpose, date, and generated/modified artifacts; record "none" when no AI tools were used.

## Safety

The baseline is not a validated parser or safety classifier. QA returns source text without inventing facts. Unsupported or unclear requests abstain. Verify provenance and licenses before data use; consult qualified local agricultural services for consequential decisions.
