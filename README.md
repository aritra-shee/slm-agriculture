# Promact Agriculture SLM

Build and evaluate a small, grounded agriculture assistant for Gujarati, Hindi, Marathi, and Roman-script queries. Project target: model size ≤1.5B parameters (or ≤3B with QLoRA), 4/8-bit inference, ≤8 GB VRAM, and ₹0 compute spend.

**Current scope:** `baseline.py` is the first deliverable: a dependency-free rule-based parser and extractive, snippet-only QA baseline. It is not a trained model. No data has been downloaded, and no model training or AI-assisted code generation has been run in this repository yet.

## Run the baselines

Requires Python 3.10+; no third-party packages.

```bash
python baseline.py parser parser_eval.jsonl
python baseline.py qa qa_eval.jsonl
```

Parser JSONL rows require `query`; optional `script` (`native` or `roman`) and gold `crop`/`query_category` fields enable separate native-vs-Roman crop accuracy and category macro-F1. Each output row includes a `prediction` with exactly `crop`, `query_category`, and `specific_entity`. The metrics summary is written to stderr. QA rows use `query` and a trusted `snippet`; output is an extractive sentence of at most 80 words or an abstention referring users to KVK / Kisan Call Centre. This simple baseline may miss language, intent, or safety cues; do not use it to provide real-world advice.

Example parser row:

```json
{"query":"કપાસનો ભાવ શું છે?","script":"native","crop":"cotton","query_category":"market_price"}
```

Example QA row:

```json
{"query":"What does the advisory say about sowing?","snippet":"Sow the recommended variety at the onset of the monsoon."}
```

## Evaluation and data requirements

- Compare the eventual SLM against **three** baselines: this non-model baseline, an untrained base model, and an untrained 7B–14B instruct model. Record model IDs, quantization, runtime, hardware/VRAM, and spend; if free hardware is unavailable, report the run as not performed rather than incur a charge.
- Build parser test sets with native-script and Roman-script queries, including typos and code-switching. Report category macro-F1 and crop accuracy separately for each script; publish label definitions and split counts.
- Evaluate grounded QA for snippet entailment, query-language match, ≤80 words, and safe abstention. Include 20–30 documented adversarial prompts, including unsupported questions and risky CIB chemical, dose/PHI, veterinary/medical, and loan requests. A refusal should direct users to a KVK or Kisan Call Centre; never infer recommendations beyond the supplied source.
- Use public data only. For every dataset/source, log URL or citation, access date, license/terms, language, and transformations. Deduplicate KCC records before splitting, and enforce **zero train/test overlap** (including normalized text/near-duplicates); publish the deduplication and split procedure. Do not include data until its license and provenance are verified.
- Maintain an AI-tool usage log (tool, purpose, date, and generated/modified artifacts); explicitly record “none” when no AI tools were used.

## Safety and limitations

The rule lists are intentionally small and transparent, not a validated multilingual parser or safety classifier. QA returns source text rather than translating it; when script compatibility or evidence is unclear, it abstains. The aspirational model and resource limits above are targets, not measured results. Consult qualified local agricultural services for consequential decisions.
