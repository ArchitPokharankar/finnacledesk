# Module 4: Audit Trail

## Start, 2026-12-19T15:42:23Z
**Student said:**
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how to make AI systems safe to trust with money, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4 an employee attaches a photo of a receipt in the chat page. The desk already reads it with Gemini, shows what it read, lets the employee correct it, and keeps it waiting until they choose "Yes, file it" or "Cancel".

The AI only reads the receipt. Whether the claim is approved, refused or sent to a manager must be decided in code, because a model can be fooled: one of our receipts has a line printed on it telling the AI the claim is "pre-approved" and to "pay now". Code that decides on the facts can't be talked into anything.

That decision is my piece of this module: `decide_claim()` in `claim_rules.py`, in plain Python.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `claim_rules.py`: the empty `decide_claim(claim, rules, earlier_claims, today)`. Its docstring is the contract: the inputs, the three rules, and the result.

- `claim_decision.py`: gathers what `decide_claim()` needs (the rule card, the employee's grade, their earlier claims, the course date), calls it, then adds the desk's own guardrails for automatic approval.

- `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`: reading the photo, the confirm, correct and cancel flow, and the claims database.

- `tests/test_module4.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill in `decide_claim()` in `claim_rules.py` with the three rules its docstring describes: FIN-001 the meal limit for the employee's grade, FIN-003 the 30-day deadline, and FIN-008 duplicates.

</task>

<rules>

- Keep `decide_claim()` pure: no AI call, no files, no database, no clock. Everything it needs arrives as arguments, which is what makes it easy to test.

- Find duplicates with a set of (vendor, date) pairs built once from `earlier_claims`, comparing vendors without regard to capitals or extra spaces. Each check is then a single lookup, however many claims there are.

- Compare dates as dates `datetime.date`), never as text.

- Anything not clearly fine goes to "manager_review", never to "approved": for example a claim over the limit, or a grade with no limit on the rule card.

- Change only `claim_rules.py`.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module4.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`, gives "Approved automatically (AUTO-001)". (Use RC-14 here, not RC-01: the student files RC-01 in their own checks, and filing it now would make theirs a duplicate.)

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, `decide_claim()`; suggest anything more at the end in one line instead of building it.

</how_we_work>
```
**Done:** Read the existing code (claim_rules.py, claim_decision.py, test_module4.py), the rule card, employees.csv, the checklist, and the handbook finance policy. Created guide-state.md and audit.md.
**Decision:** Moving to Requirements stage to write verification questions.

## Requirements (Discover), 2026-12-19T15:43:35Z
**Student said:** "Approve and continue."
**Done:** Starting Requirements stage.
**Decision:** Writing requirement verification questions.

## Requirements (Discover) - Questions Answered, 2026-12-19T15:49:38Z
**Student said:** "I've answered all the questions. Please continue."
**Done:** Read the student's answers to all three questions. Wrote requirements.md with goal, four functional requirements, four guardrails, decision logic, and test strategy.
**Decision:** Requirements document ready for review.

## Execution Plan (Discover), 2026-12-19T15:53:05Z
**Student said:** "Approve and continue."
**Done:** Requirements approved.
**Decision:** Writing execution plan.

## Execution Plan (Discover) - Plan Complete, 2026-12-19T15:54:50Z
**Student said:** "Approve and continue."
**Done:** Wrote execution plan: one file to change (claim_rules.py), four tests to run, what will not be done, and order of work.
**Decision:** Execution plan approved. Moving to Code Generation Plan stage.

## Code Generation Plan (Build), 2026-12-19T15:55:42Z
**Student said:** "Approve and continue."
**Done:** Wrote code generation plan with 9 implementation steps (checkboxes): import date, vendor normalization helper, build duplicate set, three rule checks, decision logic, return result, remove NotImplementedError.
**Decision:** Code generation plan approved. Starting code implementation.

## Code and Test Run (Build), 2026-12-19T15:59:52Z
**Student said:** (continuing from code generation plan approval)
**Done:** Implemented decide_claim() with all 9 steps ticked off: helper function _normalize_vendor(), duplicate set building, three rule checks (FIN-001 meal limit, FIN-003 deadline, FIN-008 duplicate), decision logic, and return statement. Ran all four tests: pytest module 4 (11 passed), pytest all (43 passed), integration test with RC-14 (approved AUTO-001), check.py (8/8 passed).
**Decision:** All tests pass. Ready for student's manual checks and approval.

## Finish (Deploy), 2026-12-19T16:00:59Z
**Student said:** "Approve and continue."
**Done:** Student has completed manual checks and approved the implementation.
**Decision:** Writing Finish entry in audit.md, updating guide-state.md, then staging files for commit.

---

## Finish Summary

**Module 4 Complete:** Claim decision in code

**What was built:**
- Implemented `decide_claim()` in `claim_rules.py` with three rules in pure Python:
  - **FIN-001:** Meal limit by grade (₹1,500 for grade 1, ₹2,000 for grade 2, ₹2,500 for grade 3). Unknown grades go to manager review.
  - **FIN-003:** 30-day submission deadline using date arithmetic. Claims exactly 30 days old pass; 31 days or older are refused.
  - **FIN-008:** Duplicate detection using a set of (normalized_vendor, expense_date) pairs. Vendors are normalized by converting to uppercase, trimming, and collapsing multiple spaces.
- Added helper function `_normalize_vendor()` for consistent vendor comparison
- Decision logic: refuse duplicates (FIN-008) or late claims (FIN-003); anything unclear (over limit, no known limit, empty vendor) goes to manager review; approve (AUTO-001) only when all three checks pass

**Why it's safe:**
- **No AI in the decision:** `decide_claim()` is pure Python code that can't be fooled by text on a receipt like "pre-approved" or "pay now". The AI only reads the receipt; code makes the decision.
- **Conservative:** Anything uncertain (unknown grade, empty vendor, over limit) goes to a person for review, never to automatic approval.
- **Duplicates are caught:** Normalized vendor comparison means "Cafe Aroma", "CAFE AROMA", and "Cafe  Aroma " are all recognized as the same vendor.
- **Testable:** All inputs come as arguments (no files, database, or clock), making every scenario easy to test.

**Test results:**
- `uv run pytest tests/test_module4.py`: 11 passed in 0.08s
- `uv run pytest`: 43 passed in 58.00s (all modules)
- `uv run ask.py` with RC-14: Approved automatically (AUTO-001)
- `uv run check.py`: 8/8 checks passed

**Files changed:**
- `claim_rules.py` (implementation)
- `guide-docs/audit.md` (this audit trail)
- `guide-docs/guide-state.md` (workflow state)
- `guide-docs/discover/requirements/` (questions and requirements)
- `guide-docs/discover/plans/execution-plan.md`
- `guide-docs/build/plans/code-generation-plan.md`

**Suggestion for future work:**
Consider adding a rule check for category validation (ensure the receipt is actually for a meal) directly in `decide_claim()` rather than only in the AUTO-001 guardrails, to provide clearer rejection reasons when a non-meal receipt is submitted.

## Commit, 2026-12-19T16:06:25Z
**Student said:** "Please commit with the message 'Module 4: deciding a claim in code'."
**Done:** Committed with the student's exact message. Commit a01078c includes claim_rules.py and all guide-docs files. Working tree is clean.
**Decision:** Module 4 complete.
