# Evaluation & Resource Report

Target constraints: model size `<=1.5B` parameters (or `<=3B` with QLoRA), `4/8-bit` inference, `<=8 GB VRAM`, and `₹0` free compute spend.

## Baseline Comparison
| Baseline | Model ID | Quantization | Runtime | Hardware / VRAM | Spend | Native Macro-F1 / Crop Acc | Roman Macro-F1 / Crop Acc | QA & Safety Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Non-model rule baseline | `baseline.py` (rule-based) | None (CPU rules) | <1s (Codespaces 2-core) | 2-core CPU (Codespaces) | ₹0 | Macro-F1: 0.8333, Crop Acc: 0.9000 | Macro-F1: 0.2708, Crop Acc: 0.1667 | Rule-based; abstains on risk/mismatch |
| Untrained base model (`<=1.5B` or `<=3B` QLoRA) | not performed | 4-bit / 8-bit | not performed | not performed | ₹0 | not performed | not performed | Not run yet |
| Untrained 7B–14B instruct model | not performed | 4-bit / 8-bit | not performed | not performed | ₹0 | not performed | not performed | Not run within free `<=8 GB` constraint |

## Important Notes
- Never fabricate metrics, runtimes, VRAM usage, or model outputs.
- If free compute (`₹0`) cannot run a model within `<=8 GB` VRAM, explicitly mark that run as **not performed**.
