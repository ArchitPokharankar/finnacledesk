# Execution Plan - Module 5

## Files to Change

### 1. `links.py` (modify)
Fill in the four empty functions:
- `sign()`: Generate HMAC-SHA256 signature using `hmac` and `hashlib` modules
- `make_token()`: Build token string from components and sign the first three parts
- `check_token()`: Validate format with regex, verify signature with timing-safe comparison, check expiry
- `record_decision()`: Execute guarded UPDATE and return whether a row was affected

**Order:** Implement in sequence (sign → make_token → check_token → record_decision) since each builds on the previous.

## Tests to Run

### Module 5 tests
- `uv run pytest tests/test_module5.py` - All 10 tests for the four functions

### Regression tests
- `uv run pytest` - All tests from earlier modules must still pass

### Integration tests
- `uv run approvals.py list` - Show waiting claims with links
- `uv run approvals.py decide "<link>"` - Record first decision, reject second

### Quality checks
- `uv run check.py` - Code quality and style verification

## What Will Not Be Done

- No changes to any given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`)
- No web server testing (the terminal commands test the same logic)
- No new database tables or schema changes (approval_requests table already exists from Module 4)
- No changes to the token format or key management (already defined in approvals.py)
- No additional validation beyond what the tests require (strict format, signature, expiry)

## Implementation Notes

The implementation is one focused unit of work: four pure Python functions with no web or database dependencies in links.py itself. The functions are called by approvals.py which handles all I/O (key loading, database access, web responses). This separation keeps the security logic testable in isolation.
