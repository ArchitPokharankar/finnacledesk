# Module 4: Code Generation Plan

## Implementation Steps

### Step 1: Import datetime.date
- [x] Add `from datetime import date` at the top of `claim_rules.py` (or verify it's already imported)

### Step 2: Helper function for vendor normalization
- [x] Create a helper function `_normalize_vendor(vendor: str) -> str` inside `decide_claim()` or at module level
- [x] Convert vendor to uppercase with `.upper()`
- [x] Strip leading/trailing whitespace with `.strip()`
- [x] Collapse multiple spaces into one using `.split()` then `" ".join()`
- [x] Return empty string if the result is empty (all whitespace vendor)

### Step 3: Build the duplicate detection set
- [x] At the start of `decide_claim()`, create an empty set called `seen`
- [x] Loop through `earlier_claims` list
- [x] For each claim, normalize the vendor and pair it with the expense_date: `(normalized_vendor, expense_date)`
- [x] Add each pair to the `seen` set

### Step 4: Check FIN-001 (meal limit)
- [x] Get the meal limit for the claim's grade: `limit = rules["meal_limit"].get(claim["grade"])`
- [x] If limit is None (grade not found), set `fin001_passed = False`
- [x] Otherwise, check if `claim["amount"] <= limit`, set `fin001_passed` accordingly
- [x] Create a human-readable "checked" string showing the amount, limit, and grade
- [x] Store the check dict: `{"rule_id": "FIN-001", "name": "Meal limit for grade", "checked": ..., "passed": fin001_passed}`

### Step 5: Check FIN-003 (30-day deadline)
- [x] Parse the expense_date string to a date object: `expense_date = date.fromisoformat(claim["expense_date"])`
- [x] Calculate age in days: `age_days = (today - expense_date).days`
- [x] Check if `age_days <= rules["max_age_days"]` (30), set `fin003_passed` accordingly
- [x] Create a human-readable "checked" string showing the expense date, age in days, and deadline
- [x] Store the check dict: `{"rule_id": "FIN-003", "name": "Submission deadline", "checked": ..., "passed": fin003_passed}`

### Step 6: Check FIN-008 (duplicate)
- [x] Normalize the claim's vendor using the helper function
- [x] Check if `(normalized_vendor, claim["expense_date"])` is in the `seen` set
- [x] Set `fin008_passed = False` if found (duplicate), `True` if not
- [x] Create a human-readable "checked" string showing the vendor, date, and whether a duplicate was found
- [x] Store the check dict: `{"rule_id": "FIN-008", "name": "Duplicate claim", "checked": ..., "passed": fin008_passed}`

### Step 7: Determine the decision and decided_by
- [x] Create the checks list in order: `checks = [fin001_check, fin003_check, fin008_check]`
- [x] If `not fin008_passed` (duplicate), set `decision = "refused"` and `decided_by = "FIN-008"`
- [x] Else if `not fin003_passed` (late), set `decision = "refused"` and `decided_by = "FIN-003"`
- [x] Else if `not fin001_passed` (over limit or no limit), set `decision = "manager_review"` and `decided_by = ""`
- [x] Else if the normalized vendor is empty (uncertain vendor), set `decision = "manager_review"` and `decided_by = ""`
- [x] Else all three checks passed and vendor is known, set `decision = "approved"` and `decided_by = "AUTO-001"`

### Step 8: Return the result
- [x] Return `{"decision": decision, "decided_by": decided_by, "checks": checks}`

### Step 9: Remove the NotImplementedError
- [x] Delete the `raise NotImplementedError(...)` line from the original function

## Verification After Implementation

- [x] Read the completed function to verify all steps are present
- [x] Check that the function signature and docstring are unchanged
- [x] Verify no AI calls, file operations, or database queries are in the function
