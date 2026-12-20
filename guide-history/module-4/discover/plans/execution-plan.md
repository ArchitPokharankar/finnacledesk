# Module 4: Execution Plan

## Files to Change

### 1. `claim_rules.py` (modify)
Fill in the `decide_claim()` function body with the three-rule decision logic. This is the only application code change for this module.

**Changes:**
- Import `datetime.date` at the top (or use `from datetime import date`)
- Build a set of (normalized_vendor, expense_date) pairs from `earlier_claims` for duplicate detection
- Implement the three checks (FIN-001, FIN-003, FIN-008) in order
- Create the return dictionary with decision, decided_by, and checks list
- Apply the decision logic: approve if all pass, refuse if deadline or duplicate fails, manager_review otherwise

## Tests to Run

### Unit tests (locked, must pass as-is)
- `uv run pytest tests/test_module4.py` - All 11 tests in the locked test file must pass
- `uv run pytest` - All tests from earlier modules must continue to pass

### Integration test
- `uv run ask.py --receipt receipts/RC-14.png --as E012` - Upload receipt RC-14 and confirm it reads correctly
- `uv run ask.py "Yes, file it" --as E012` - File the claim and verify it shows "Approved automatically (AUTO-001)"

### Code quality
- `uv run check.py` - All quality checks must pass (no style violations, type issues, or security warnings)

## What I Will Not Do

- **No changes to the locked test file** `tests/test_module4.py` - These tests define the contract
- **No changes to given files** like `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, or `handler.py` - They already work
- **No new data files or rule changes** - Use the existing `rule_card.csv` and `employees.csv` as-is
- **No extra features** - Only the three rules (FIN-001, FIN-003, FIN-008) in `decide_claim()`. Suggestions for additional validation or logging can go in the Finish notes, not in the code.
- **No AI calls or external dependencies** - The function is pure Python using only the standard library

## Order of Work

1. **Read the existing code** - Review `claim_rules.py` docstring, `claim_decision.py` to see how decide_claim is called, and `tests/test_module4.py` to understand all test cases
2. **Implement decide_claim()** - Write the function body in one pass following the requirements and decision logic
3. **Run the tests** - Execute all four test commands and verify they pass
4. **Fix any failures** - If tests fail, debug and fix until all pass

This is one unit of work: a single function implementation with comprehensive tests.
