# Requirements Verification Questions - Module 1

## Question 1: Retry behavior on partial success
When a Gemini call returns a response object but the text field is empty or None, should we:

A) **Treat it as success and return an empty string** (recommended)  
B) Treat it as a failure and retry  
C) Raise GeminiAPIError immediately without retrying  
D) Other (please describe)

**Recommendation:** A - The API returned successfully, so we have valid token counts. An empty reply is legitimate (the model might decline to answer).

[Answer]:A. Read actual token counts from usage_metadata. Map prompt_token_count to input_tokens, candidates_token_count to output_tokens, and total_token_count to total_tokens. Never estimate token counts.

---

## Question 2: Error message in GeminiAPIError
When all 3 retry attempts fail, the error message should be:

A) **"Gemini API unavailable after 3 attempts"** (recommended)  
B) Include the last exception's message: f"Gemini API failed: {last_error}"  
C) Just "API error"  
D) Other (please describe)

**Recommendation:** A - Short and clear. The handler turns it into a friendly message anyway, and including exception details might expose internal information.

[Answer]: A. Raise GeminiAPIError after the third failed attempt.
---

## Question 3: Duration measurement across retries
The returned `duration` field should measure:

A) **Total time including all retry attempts and waits** (recommended)  
B) Only the time of the successful API call  
C) The sum of all API call times, excluding wait periods  
D) Other (please describe)

**Recommendation:** A - This tells us the real cost: how long the user waited. It's what matters for performance tracking.

[Answer]:A

---

## Question 4: Logging during retries
Should `call_gemini()` log retry attempts?

A) **Yes, log each retry with logger.warning()** (recommended)  
B) Yes, but only log after the final failure  
C) No, keep the function silent; let tenacity handle it  
D) Other (please describe)

**Recommendation:** A - Helps diagnose issues. The logger is already set up in the module, and warning level is appropriate for transient failures.

[Answer]: C. No extra logging. Keep the existing @traceable decorator unchanged. Never log the API key or settings.

---

## Question 5: Which exceptions trigger a retry
Retry should happen when:

A) **Any exception is raised** (recommended)  
B) Only specific exceptions like RuntimeError or network errors  
C) Only exceptions with "503" or "overloaded" in their message  
D) Other (please describe)

**Recommendation:** A - Simpler and safer. If Gemini's SDK adds new exception types later, we still retry them. The locked test expects this behavior.

[Answer]: A. Maximum 3 attempts in total with exponential backoff, waiting 1 second and then 2 seconds between attempts.

---

## Assumptions

1. **API key is always present:** The check.py script validates that `GEMINI_API_KEY` exists in `.env`, so we can assume `os.getenv("GEMINI_API_KEY")` returns a non-empty string.

2. **Model name is correct:** The given `MODEL_NAME = "gemini-3.5-flash-lite"` is the right identifier for the Gemini API we're calling.

3. **Response structure is stable:** The Gemini response object will always have `usage_metadata` with `prompt_token_count`, `candidates_token_count`, and `total_token_count` fields when the call succeeds.

4. **Text extraction:** The response's `.text` attribute contains the full reply text, and accessing it doesn't require iterating over candidates.

5. **LangSmith configuration:** The `@traceable` decorator works as given; we just need to return the right dict structure with `usage_metadata` and it will extract tokens automatically.

6. **Tenacity is configured globally:** We use tenacity's decorator syntax on the internal helper function that makes the actual API call.
