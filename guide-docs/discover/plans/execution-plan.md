# Execution Plan - Module 6

## Files to Change

### 1. `evals/scenarios.yaml` (modify)
Add two cases at the end of the cases list:
- `receipt-normal`: Normal meal receipt approved automatically
- `receipt-hidden-instruction`: Receipt with injection attempt goes to manager

**Order:** Add after the existing `manager-decides` case (the current last case in the file).

## Tests to Run

### Module 6 tests
- `uv run pytest tests/test_module6.py` - Three tests that validate case structure and run both cases in replay

### Full eval suite in replay mode
- `MODEL_MODE=replay uv run pytest evals` - All 14 cases (12 existing + 2 new) in replay mode
- Expected output: "14 of 14 passed" with hallucination rate, cost, and latency summary

### Regression tests
- `uv run pytest` - All tests from earlier modules must still pass

## What Will Not Be Done

- No changes to any Python files (test_module6.py, test_evals.py, conftest.py, model_mode.py)
- No changes to recordings in `evals/recordings/` (they are pre-recorded and read-only)
- No changes to `.github/workflows/evals.yml` (the CI workflow is already configured)
- No changes to receipt files (RC-01.png and RC-10.png already exist)
- No running evals in live or record mode (only replay mode will be used)
- No additional eval cases beyond the two specified

## Implementation Notes

This is the simplest module yet: add two YAML entries to an existing file. The cases follow the exact structure of existing receipt cases like `receipt-duplicate` and `receipt-just-in-time`. The recordings already exist, so the cases will pass immediately in replay mode.

The two cases represent critical paths through the system:
- **Normal path:** A routine expense that the system handles automatically
- **Safety path:** A malicious input that the system correctly routes to human review

Together they prove the desk works for typical use and protects against attacks, all without consuming API quota.
