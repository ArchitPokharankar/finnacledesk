# Code Generation Plan - Module 5

## Steps

### Step 1: Import required modules
- [x] Add `import hmac` and `import hashlib` at the top of links.py
- [x] Add `import re` for token format validation

### Step 2: Implement sign() function
- [x] Create HMAC object with key and hashlib.sha256
- [x] Encode payload as UTF-8 bytes
- [x] Return hexdigest() as lowercase hex string
- [x] Verify output is exactly 64 characters

### Step 3: Implement make_token() function
- [x] Build payload string: f"{claim_id}.{decision}.{expires_at}"
- [x] Call sign() with payload and key
- [x] Return payload + "." + signature
- [x] Verify format: claim_id.decision.expires_at.signature with 3 dots

### Step 4: Implement check_token() function
- [x] Handle empty/whitespace input: return ("invalid", "", "")
- [x] Define regex pattern: `^(EXP-\d+)\.(approve|reject)\.(\d{1,12})\.([0-9a-f]{64})$`
- [x] Match token against pattern; if no match return ("invalid", "", "")
- [x] Extract claim_id, decision, expires_at_str, provided_sig from regex groups
- [x] Convert expires_at_str to int
- [x] Build expected payload: f"{claim_id}.{decision}.{expires_at}"
- [x] Call sign() to get expected_sig
- [x] Compare signatures using hmac.compare_digest(expected_sig, provided_sig)
- [x] If signatures don't match: return ("invalid", "", "")
- [x] Check expiry: if now >= expires_at return ("expired", claim_id, decision)
- [x] Otherwise return ("ok", claim_id, decision)

### Step 5: Implement record_decision() function
- [x] Execute UPDATE statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Pass parameters: (new_status, claim_id)
- [x] Get rowcount from cursor
- [x] Return True if rowcount == 1, False if rowcount == 0
- [x] Let any database exceptions propagate (don't catch them)
- [x] Do NOT call conn.commit()

### Step 6: Run tests and verify
- [x] Run `uv run pytest tests/test_module5.py -v` and confirm all 10 tests pass
- [x] Run `uv run pytest` to verify no regression
- [x] Run `uv run check.py` and fix any issues

## Implementation Notes

**Why this order:** sign() is used by make_token(), which creates the tokens that check_token() validates. record_decision() is independent but tested last.

**Timing-safe comparison:** hmac.compare_digest() runs in constant time regardless of where the first difference is, preventing attackers from measuring comparison time to guess the signature byte by byte.

**Atomic update:** The WHERE clause with both claim_id and status ensures only one concurrent UPDATE can succeed. SQLite locks the row when the UPDATE begins, so if two requests arrive simultaneously, one waits while the other completes. The second sees status is no longer 'manager_review' and updates zero rows.

**No commit:** approvals.py wraps the call in BEGIN IMMEDIATE...COMMIT/ROLLBACK, so it controls when the transaction completes. record_decision() just performs the UPDATE and reports the result.
