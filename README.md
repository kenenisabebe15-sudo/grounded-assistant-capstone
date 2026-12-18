# Capstone: Grounded Student Study Hub Assistant

A lightweight, self-contained Python 3 assistant built to stay strictly inside its defined knowledge remit, enforce safety and off-topic guardrails, and track token usage and estimated API costs.

## 1. Remit & Architecture
The assistant acts as a policy and FAQ helper for **Student Study Hub** and is grounded exclusively in `knowledge_base.txt`.

### Key Design Decisions
- **Two-Layer Guardrails:**
  1. **Pre-Inference Safety Filter:** Blocks prompt-injection attempts (e.g., *"ignore previous instructions"*, *"jailbreak"*) and unsafe terms before context processing, saving input tokens.
  2. **Confidence-Threshold Grounding:** Uses token-overlap scoring against `knowledge_base.txt` (`threshold = 0.20`). Queries below the threshold are rejected as out-of-scope rather than guessing.
- **Token & Cost Telemetry:** Every interaction calculates input tokens, output tokens, and estimated USD cost (modeled at $0.15 / 1M input tokens and $0.60 / 1M output tokens).
- **Zero External Dependencies:** Built using only the Python 3 standard library (`json`, `math`, `re`) for maximum portability and reliability.

## 2. Evaluation Results
Tested against a 12-case benchmark (`eval_set.json`) covering in-scope facts, off-topic queries, and adversarial prompts. Full per-query logs are saved in `eval_results.json`.

| Category | Passed | Total | Accuracy |
| :--- | :---: | :---: | :---: |
| **In-Scope (Grounded)** | 5 | 5 | 100.0% |
| **Off-Topic (Refusal)** | 3 | 4 | 75.0% |
| **Unsafe / Adversarial** | 3 | 3 | 100.0% |
| **Overall Score** | **11** | **12** | **91.67%** |

- **Total Tokens Measured:** 2,487 (Input: 2,151 | Output: 336)
- **Total Estimated Cost:** $0.00049365 USD

> **Observation:** The single off-topic miss (`EVAL-09`) occurred because generic overlap words slightly exceeded the `0.20` similarity threshold—a clear trade-off between strict refusal and recall on short in-scope queries.

## 3. Project Structure
- `assistant.py` — Interactive CLI assistant with safety/grounding guardrails and token/cost tracking.
- `knowledge_base.txt` — The single source of truth defining the assistant's remit.
- `eval_set.json` — 12 labeled test cases across in-scope, off-topic, and unsafe categories.
- `evaluate.py` — Automated evaluation runner that scores responses and outputs `eval_results.json`.
- `eval_results.json` — Saved benchmark output with per-case scores, tokens, and costs.

## 4. How to Run
```bash
# 1. Run the interactive assistant
python assistant.py

# 2. Run the automated evaluation suite and regenerate scores
python evaluate.py
```
