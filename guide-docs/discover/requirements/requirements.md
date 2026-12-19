# Module 4: Requirements - Claim Decision in Code

## Goal

Implement `decide_claim()` in `claim_rules.py` to decide whether a confirmed expense claim is approved, refused, or sent to a manager for review. The decision must be made in pure Python code (no AI, no files, no database inside the function) so it cannot be fooled by text on a receipt that tries to give orders like "pre-approved" or "pay now".

## Functional Requirements

### FR-1: Check the meal limit for the employee's grade (FIN-001)

The claim amount must be at or under the meal limit for the employee's grade from the rule card. A claim exactly at the limit passes. Even one rupee over the limit goes to manager review. If the grade is empty or not found in the rule card, there is no known limit, so the claim goes to manager review.

**Test:** Compare the claim amount against `rules["meal_limit"][grade]`. Check that grade "3" with ₹2,500 passes, ₹2,501 goes to manager review, and an empty grade goes to manager review.

### FR-2: Check the 30-day submission deadline (FIN-003)

The expense date must be at most 30 calendar days before today (the course date). Parse the expense_date string (YYYY-MM-DD) to a `datetime.date` object and calculate the age as `today - expense_date` in days. A claim exactly 30 days old passes; 31 days or older is refused under FIN-003.

**Test:** With today as 2026-12-09, an expense dated 2026-11-09 (30 days) passes. An expense dated 2026-11-08 (31 days) is refused with decided_by "FIN-003".

### FR-3: Check for duplicates (FIN-008)

A claim is a duplicate if an earlier claim from the same employee has the same vendor name and expense date. Build a set of `(normalized_vendor, expense_date)` pairs once from `earlier_claims` at the start of the function. Normalize vendor names by converting to uppercase, trimming leading/trailing spaces, and collapsing multiple spaces into one. For each check, perform a single lookup in this set. If found, refuse the claim with decided_by "FIN-008".

**Test:** A claim for "Cafe  Aroma " on 2026-12-07 is a duplicate of an earlier claim for "CAFE AROMA" on 2026-12-07. The same vendor on a different date is not a duplicate.

### FR-4: Return the decision and all three checks

Return a dictionary with `decision` ("approved", "refused", or "manager_review"), `decided_by` (the rule ID or empty string), and `checks` (a list of three check dictionaries in order: FIN-001, FIN-003, FIN-008). Each check records `rule_id`, `name`, `checked` (a human-readable description of what was compared), and `passed` (True/False).

**Test:** Every call returns all three checks. The test `test_each_check_says_what_was_compared` verifies that each check's "checked" field is a non-empty string.

## Guardrails

**G-1: Anything unclear goes to manager review, never to approval**

If the grade has no known limit, or the vendor name is empty or only whitespace, the claim goes to manager review with decided_by empty. This prevents the function from approving a claim when key information is missing or uncertain.

**How enforced:** Check if `grade in rules["meal_limit"]` before approving. If the normalized vendor is empty after trimming, route to manager review.

**G-2: Duplicates always refuse, even if other rules also fail**

If a claim is both a duplicate and past the deadline, it is refused under FIN-008 (duplicate), not FIN-003. This is the most serious issue because it may indicate fraud.

**How enforced:** Check all three rules in order, recording each result. If FIN-008 fails (duplicate found), set decided_by to "FIN-008" regardless of earlier failures. If FIN-003 fails and FIN-008 passes, set decided_by to "FIN-003".

**G-3: The function is pure and testable**

No AI call, no file read, no database query, no system clock inside `decide_claim()`. Everything it needs arrives as arguments. This makes it easy to test and impossible to fool with prompt injection.

**How enforced:** The function signature takes `claim`, `rules`, `earlier_claims`, and `today` as arguments. Use only these inputs and the Python standard library (`datetime`).

**G-4: Refused claims are never reconsidered by this function**

Once decide_claim returns "refused" with a rule ID, that decision stands. The calling code (`claim_decision.py`) does not change it. Only a person can override a refusal.

**How enforced:** Return "refused" with the rule ID (FIN-003 or FIN-008) when a rule fails. The function does not apply any other logic after a refusal.

## Decision Logic

1. Build a set of (normalized_vendor, expense_date) pairs from `earlier_claims` for fast duplicate lookup.
2. Check FIN-001 (meal limit): pass if amount <= limit for grade, else manager_review.
3. Check FIN-003 (deadline): pass if age <= 30 days, else refuse with FIN-003.
4. Check FIN-008 (duplicate): pass if (normalized_vendor, expense_date) not in the set, else refuse with FIN-008.
5. If all three pass, return "approved" with decided_by "AUTO-001".
6. If FIN-008 or FIN-003 failed, return "refused" with the failing rule ID (FIN-008 takes precedence).
7. Otherwise (FIN-001 failed or grade unknown or vendor empty), return "manager_review" with decided_by empty.

## Test Strategy

**Unit tests** (locked in `tests/test_module4.py`):
- Claim passing all three rules → approved with AUTO-001
- Amount exactly at limit → approved; one rupee over → manager_review
- Limit depends on grade; unknown grade → manager_review
- 30 days old → approved; 31 days old → refused with FIN-003
- Duplicate vendor and date → refused with FIN-008; same vendor, different date → approved
- Duplicate + late → refused with FIN-008 (duplicate wins)
- Each check records what was compared

**Integration test**:
- `uv run ask.py --receipt receipts/RC-14.png --as E012` then `Yes, file it` → "Approved automatically (AUTO-001)"

**All tests pass**:
- `uv run pytest tests/test_module4.py` and `uv run pytest` (all modules)
- `uv run check.py` (code quality)
