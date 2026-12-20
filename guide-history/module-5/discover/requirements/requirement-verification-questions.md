# Requirements Verification Questions - Module 5

## Questions

### Question 1: Token format validation strictness
When validating a token in `check_token()`, should we reject tokens with extra trailing characters after the signature, or should we accept them as long as the core format claim_id.decision.expiry.signature is correct?

**Options:**
- A. Reject tokens with any extra characters (strict parsing)
- B. Accept tokens as long as the core four parts are present and valid
- C. Strip whitespace but reject other extra characters
- **D. Reject any deviation from exact format: EXP-\d+.(approve|reject).\d{1,12}.[0-9a-f]{64}** ← Recommended

**Why:** The test `test_a_badly_formed_token_is_refused` expects strict validation, and security best practice is to reject anything that doesn't match the exact expected format.

[Answer]: D. Reject any deviation from the exact token format. Validate the format and signature before checking expiry, so invalid takes priority over expired. Sign the first three parts joined by dots (claim_id.decision.expires_at) using HMAC-SHA256. Compare signatures using hmac.compare_digest, never ==.

---

### Question 2: Claim ID format validation
Should `check_token()` validate that claim IDs strictly match the pattern EXP-\d+ (EXP- followed by digits), or accept any claim_id string?

**Options:**
- **A. Validate strictly: claim IDs must match EXP-\d+** ← Recommended
- B. Accept any non-empty string as a claim ID
- C. Validate that it starts with EXP- but allow any characters after
- D. Other (please describe)

**Why:** The docstring for check_token() says "claim IDs look like EXP-0035", suggesting this is part of the validation, and the test pattern uses this format.

[Answer]: A. Validate claim IDs strictly using the EXP- prefix followed by digits.

---

### Question 3: Expiry time boundary
When a token's expiry equals the current time (now == expires_at), should it be treated as expired or still valid?

**Options:**
- **A. Expired (now >= expires_at means expired)** ← Recommended
- B. Still valid (only now > expires_at means expired)
- C. Other (please describe)

**Why:** The test `test_an_expired_link_is_refused` creates a token with expiry=NOW and checks it at NOW, expecting "expired", which confirms that at-or-after means expired.

[Answer]: A. A link is expired when now >= expires_at. For an expired link, return the claim ID and decision extracted from the token. For an invalid link, return empty strings for both.

---

### Question 4: Empty or whitespace-only tokens
How should `check_token()` handle empty strings or whitespace-only input?

**Options:**
- **A. Return ("invalid", "", "") immediately** ← Recommended
- B. Attempt to parse and let it fail naturally
- C. Strip whitespace first, then validate
- D. Other (please describe)

**Why:** Empty input can't match the required format, so rejecting it early is clearer and safer.

[Answer]: A. Return ("invalid", "", "") immediately for empty or whitespace-only tokens. The secret key must remain in data/approval.key and must never be printed, logged or committed.

---

### Question 5: Database error handling in record_decision
If the UPDATE in `record_decision()` fails due to a database error (not just zero rows updated), should the function raise the exception or return False?

**Options:**
- **A. Let the exception propagate to the caller** ← Recommended
- B. Catch all exceptions and return False
- C. Log the error and return False
- D. Other (please describe)

**Why:** approvals.py wraps the call in try/except and handles rollback, so letting exceptions propagate gives the caller control over error handling.

[Answer]: A. Let database exceptions propagate to approvals.py. Use a single guarded UPDATE with WHERE claim_id = ? AND status = 'manager_review'. Use the affected row count to determine whether the decision was recorded. Do not perform a separate read before updating. approvals.py manages commits and rollbacks; record_decision() must not commit.

---

## Assumptions

1. **HMAC encoding:** The payload for HMAC-SHA256 will be encoded as UTF-8 bytes, as specified in the sign() docstring.

2. **Signature case:** The signature will be output as lowercase hexadecimal (as shown in test_the_signature_is_hmac_sha256_in_hex).

3. **Token parts separator:** The three parts that form the payload for signing are joined with dots (claim_id.decision.expires_at), as shown in approvals.py and the docstrings.

4. **Decision values:** Only "approve" and "reject" are valid decision values, as shown in approvals.py's DECISIONS dictionary.

5. **Expiry format:** The expiry is an integer timestamp (seconds since Unix epoch, UTC), validated as digits only in the token format.

6. **Database transaction:** record_decision() does not commit because approvals.py manages the transaction boundaries (BEGIN IMMEDIATE, COMMIT/ROLLBACK).
