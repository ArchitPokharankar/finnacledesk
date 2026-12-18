# Requirements - Module 1: Gemini API Call

## Goal
Implement `call_gemini(message_text, system_instruction)` in `gemini_client.py` to reliably call Gemini's API, return the response with accurate token counts, and retry automatically when the service is temporarily unavailable.

## Functional Requirements

### FR1: Make the Gemini API call
The function accepts a message string and system instruction, creates a Gemini client using the API key from environment variable `GEMINI_API_KEY`, and calls `client.models.generate_content()` with:
- `model`: the given `MODEL_NAME` constant
- `contents`: the message text
- `config`: `types.GenerateContentConfig(system_instruction=system_instruction)`

**Test:** Locked test `test_it_sends_the_question_and_the_instruction` verifies the correct parameters are passed.

### FR2: Return the response with real token counts
The function returns a dict with three fields:
- `reply`: the response text from Gemini (empty string if no text)
- `usage_metadata`: a dict with `input_tokens` (from `prompt_token_count`), `output_tokens` (from `candidates_token_count`), and `total_tokens` (from `total_token_count`), all read from the response's `usage_metadata` attribute
- `duration`: the total seconds the call took, including any retries and waits

Token counts must be read from the API response, never estimated or invented. LangSmith calculates cost from these values.

**Test:** Locked test `test_it_returns_the_real_token_counts` checks the token mapping. Test `test_it_reports_how_long_the_call_took` checks duration is a non-negative number.

### FR3: Retry failed calls automatically
If the API call raises any exception, retry it automatically. Make at most 3 attempts in total, waiting between attempts with exponential backoff (1 second after the first failure, 2 seconds after the second). After 3 failed attempts, raise `GeminiAPIError` with message "Gemini API unavailable after 3 attempts".

**Test:** Locked test `test_a_failure_is_retried` verifies a single failure is retried and succeeds. Test `test_it_gives_up_after_three_attempts` verifies exactly 3 attempts are made before raising `GeminiAPIError`.

### FR4: Measure total duration including retries
The `duration` field measures the entire elapsed time from when `call_gemini()` starts until it returns, including all API calls, retry waits, and any other processing.

**Test:** Manual check with `uv run ask.py` shows a reasonable duration (under 10 seconds for a simple query).

## Guardrails

### G1: Never expose the API key
The API key is read from the environment using `os.getenv("GEMINI_API_KEY")`. The key must never be printed to stdout/stderr, written to a file, or included in log messages.

**Enforcement:** The function uses `os.getenv()` to read the key directly in the client constructor. No logging of the key or client object occurs. The existing logger configuration already filters out sensitive data.

**Test:** At Finish stage, `git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` on staged files must find nothing.

### G2: Keep the tracing decorator unchanged
The `@traceable` decorator above `call_gemini()` must remain exactly as given. It sends token counts and cost to LangSmith.

**Enforcement:** The decorator line is marked as "given" and will not be modified.

**Test:** Visual inspection during code review. LangSmith receives trace data when `uv run check.py` calls the function.

### G3: Handle empty responses correctly
If Gemini returns a response object but the text is empty or None, treat it as success (not a failure requiring retry) and return an empty string for `reply`.

**Enforcement:** The code checks `response.text` and uses `response.text or ""` to handle None values.

**Test:** Unit tests with fake client can return empty text to verify no retry happens.

## Testing Strategy

1. **Unit tests (locked):** `tests/test_module1.py` uses a fake Gemini client to test call structure, token mapping, retries, and error handling without needing an API key. All tests must pass.

2. **Live API test:** The locked test marked `@pytest.mark.live` calls the real Gemini API to verify end-to-end behavior. It is skipped unless `RUN_LIVE=1`.

3. **CLI integration test:** `uv run ask.py "What is FinnacleDesk?" --as E012` must print a JSON response with a reply and usage showing real token counts greater than zero.

4. **Full system check:** `uv run check.py` runs all integration checks including calling `call_gemini()` through the handler, verifying the entire stack works.

## Success Criteria

The implementation is complete when:
1. `uv run pytest tests/test_module1.py` shows all tests passed (live test skipped)
2. `uv run ask.py "What is FinnacleDesk?" --as E012` prints a reply with token counts > 0
3. `uv run check.py` shows PASS on every line
