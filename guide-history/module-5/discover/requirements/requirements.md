# Requirements - Module 5: Signed Links and First Click Wins

## Goal

Implement four functions in `links.py` that enable the manager to approve or reject expense claims through signed links. The links must be tamper-proof (any change invalidates them) and decisions must be atomic (only the first click counts, even if two arrive simultaneously).

## Functional Requirements

### FR1: HMAC-SHA256 Signature Generation
The `sign(payload, key)` function creates an HMAC-SHA256 signature of the payload using the secret key, returning exactly 64 lowercase hexadecimal characters. The payload is encoded as UTF-8 bytes before signing.

**Test:** `test_the_signature_is_hmac_sha256_in_hex` verifies the output format and that different payloads or keys produce different signatures.

### FR2: Signed Token Creation
The `make_token(claim_id, decision, expires_at, key)` function builds a token in the format `claim_id.decision.expires_at.signature`, where the signature is the HMAC-SHA256 of the first three parts joined by dots. The decision is "approve" or "reject"; the expiry is an integer Unix timestamp.

**Test:** `test_a_good_link_works` verifies that a properly constructed token starts with the correct prefix, has exactly three dots, and validates successfully.

### FR3: Strict Token Validation
The `check_token(token, key, now)` function validates a token and returns a tuple `(outcome, claim_id, decision)`. It performs these checks in order:

1. **Format validation:** The token must exactly match `EXP-\d+.(approve|reject).\d{1,12}.[0-9a-f]{64}`. Claim IDs must be EXP- followed by digits. Any deviation returns `("invalid", "", "")`.

2. **Signature validation:** The signature must match the HMAC-SHA256 of the first three parts. Signatures are compared using `hmac.compare_digest()` to prevent timing attacks. A mismatch returns `("invalid", "", "")`.

3. **Expiry check:** If `now >= expires_at`, return `("expired", claim_id, decision)`. Otherwise return `("ok", claim_id, decision)`.

**Test:** `test_a_changed_letter_is_refused` and `test_a_link_signed_with_another_key_is_refused` verify that any alteration fails validation. `test_a_badly_formed_token_is_refused` checks strict format enforcement. `test_an_expired_link_is_refused` confirms that at-or-after the expiry time means expired.

### FR4: Atomic Decision Recording
The `record_decision(conn, claim_id, new_status)` function records the manager's decision using a single guarded UPDATE statement:

```sql
UPDATE claims SET status = ?, decided_by = 'manager' 
WHERE claim_id = ? AND status = 'manager_review'
```

The WHERE clause ensures only waiting claims are updated. The function returns `True` if one row was updated (this was the first click), or `False` if zero rows were updated (someone already decided). The function does not commit; `approvals.py` manages the transaction.

**Test:** `test_the_first_click_records_the_decision` verifies the first click updates the database. `test_a_second_click_changes_nothing` confirms a second click returns False and leaves the status unchanged. `test_a_claim_that_is_not_waiting_is_never_changed` ensures claims not in manager_review status are never altered.

## Guardrails

### G1: Timing-Safe Signature Comparison
Signatures must be compared using `hmac.compare_digest()`, never with `==`. This prevents timing attacks where an attacker measures how long comparison takes to guess correct signature bytes one at a time.

**Enforcement:** The code uses `hmac.compare_digest()` in `check_token()` for all signature comparisons.

**Test:** Code review during the code generation stage will verify this.

### G2: Secret Key Protection
The secret key in `data/approval.key` must never be printed, logged, or committed to version control. It must remain accessible only to the server process.

**Enforcement:** The key is loaded by `approvals.py` and passed as a parameter. No function in `links.py` accesses the file directly. The key check at Finish stage scans staged files.

**Test:** `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` finds no matches, and `git check-ignore data/approval.key` confirms it's ignored.

### G3: Race-Free Decision Recording
Two simultaneous clicks on different decisions (approve and reject) must not cause both to succeed or leave the claim in an inconsistent state. The first click wins; all others change nothing.

**Enforcement:** `record_decision()` uses one UPDATE statement whose WHERE clause includes `status = 'manager_review'`. SQLite's row-level locking ensures only one concurrent UPDATE can match and modify the row.

**Test:** `test_a_second_click_changes_nothing` verifies that after one decision, another attempt returns False and the status remains unchanged.

## Success Criteria

The module passes when:
1. All tests in `tests/test_module5.py` pass
2. All earlier module tests still pass
3. `uv run approvals.py list` shows waiting claims with valid links
4. `uv run approvals.py decide "<link>"` records the first decision and rejects subsequent attempts
5. `uv run check.py` passes every line
