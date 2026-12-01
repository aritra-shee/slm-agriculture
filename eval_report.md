# Evaluation & Resource Report

Target constraints: model size `<=1.5B` parameters (or `<=3B` with QLoRA), `4/8-bit` inference, `<=8 GB VRAM`, and `₹0` free compute spend.

## Baseline Comparison
| Baseline | Model ID | Quantization | Runtime | Hardware / VRAM | Spend | Native Macro-F1 / Crop Acc | Roman Macro-F1 / Crop Acc | QA & Safety Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Non-model rule baseline | `baseline.py` (rule-based) | None (CPU rules) | [Record seconds] | [Record CPU/RAM] | ₹0 | [Record from stderr] | [Record from stderr] | Rule-based; abstains on risk/mismatch |
| Untrained base model (`<=1.5B` or `<=3B` QLoRA) | [Record HF model ID or "not performed"] | 4-bit / 8-bit | [Record runtime or "not performed"] | [Record GPU/VRAM or "not performed"] | ₹0 | [Record or "not performed"] | [Record or "not performed"] | [Record grounding/abstention behavior] |
| Untrained 7B–14B instruct model | [Record HF model ID or "not performed"] | 4-bit / 8-bit (if `<=8 GB` fits) | [Record runtime or "not performed"] | [Record GPU/VRAM or "not performed"] | ₹0 | [Record or "not performed"] | [Record or "not performed"] | If free `<=8 GB` hardware is unavailable, mark as "not performed" rather than paying |

## Important Notes
- Never fabricate metrics, runtimes, VRAM usage, or model outputs.
- If free compute (`₹0`) cannot run a model within `<=8 GB` VRAM, explicitly mark that run as **not performed**.
