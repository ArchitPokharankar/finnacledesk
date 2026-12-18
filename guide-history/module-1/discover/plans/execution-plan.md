# Execution Plan - Module 1: Gemini API Call

## Overview
Implement the body of `call_gemini(message_text, system_instruction)` in `gemini_client.py` to call Gemini's API with retry logic and return the response with accurate token counts.

## Files to Modify

### 1. `gemini_client.py`
**Changes:** Fill in the body of the `call_gemini()` function (lines after the docstring, replacing the `raise NotImplementedError`).

**What stays unchanged:**
- All imports at the top
- The `load_dotenv()` call
- Logger configuration
- `MODEL_NAME` constant
- `GeminiAPIError` class definition
- The `@traceable` decorator line above `call_gemini()`
- The function signature and docstring

**What we add:**
- Record start time for duration calculation
- Create Gemini client with API key from environment
- Define an internal retry-wrapped function that makes the actual API call
- Call Gemini with the specified model, contents, and system instruction config
- Extract reply text (handling None/empty cases)
- Read token counts from `usage_metadata` and map to our dict structure
- Calculate total duration
- Return dict with `reply`, `usage_metadata`, and `duration`
- Let tenacity handle retries (3 attempts, exponential backoff)
- Raise `GeminiAPIError` if all retries fail

## Tests to Run

### 1. Unit tests
**Command:** `uv run pytest tests/test_module1.py`

**What it verifies:**
- Function returns the reply text
- Real token counts are read from response (not invented)
- Message and system instruction are sent correctly
- Duration is reported as a number
- Failed calls are retried
- After 3 failures, `GeminiAPIError` is raised
- Live test is skipped (unless `RUN_LIVE=1`)

### 2. CLI integration test
**Command:** `uv run ask.py "What is FinnacleDesk?" --as E012`

**What it verifies:**
- Real Gemini API call works end-to-end
- Response JSON contains `reply` and `usage` fields
- Token counts are positive integers (proves they're real, not zero/None)

### 3. Full system check
**Command:** `uv run check.py`

**What it verifies:**
- Environment settings exist
- Chat page serves correctly
- API endpoints return expected structure
- Gemini API responds
- LangSmith tracing is configured
- Handler function integrates with `call_gemini()` correctly

## What We Will NOT Do

1. **Not modifying locked files:** The test file `tests/test_module1.py` is locked and will not be changed.

2. **Not changing given infrastructure:** Files `handler.py`, `main.py`, `ask.py`, `check.py`, and anything in `ui/` are given and working. We won't modify them.

3. **Not adding logging:** Per Q4 answer (C), we keep the function clean without extra log statements. The existing `@traceable` decorator handles observability.

4. **Not creating extra test files:** The locked tests are comprehensive. We won't add our own test file unless we discover a gap during implementation.

5. **Not touching the `.env` file:** The API key stays there. We read it but never open, print, or modify the file.

6. **Not changing library versions:** The `pyproject.toml` dependencies are given and correct.

## Implementation Order

1. **First:** Implement the basic call structure (client creation, API call, response extraction)
2. **Second:** Add retry logic with tenacity decorator
3. **Third:** Add duration tracking with time measurement
4. **Fourth:** Test with unit tests, then CLI, then full check
5. **Fifth:** Fix any issues discovered during testing

## Estimated Scope
One small unit of work: a single function body of approximately 30-40 lines of code, including the retry wrapper pattern.
