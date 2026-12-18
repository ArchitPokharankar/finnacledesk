# Code Generation Plan - Module 1: Gemini API Call

## File: `gemini_client.py`

### Step 1: Set up time tracking
- [x] Add `start_time = time.time()` at the beginning of `call_gemini()` to track total duration including retries

### Step 2: Define the retry-wrapped API call function
- [x] Create an internal function `_make_api_call()` that will be decorated with tenacity's retry logic
- [x] Add the `@retry` decorator with `stop=stop_after_attempt(3)` and `wait=wait_exponential(multiplier=1, min=1, max=4)`
- [x] This decorator will automatically retry on any exception, waiting 1s, then 2s, then giving up

### Step 3: Implement the API call inside the retry wrapper
- [x] Inside `_make_api_call()`, create the Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call the API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- [x] Return the response object

### Step 4: Call the retry-wrapped function and handle success/failure
- [x] Wrap the call in a try/except block
- [x] In the try block, call `response = _make_api_call()`
- [x] In the except block, catch any exception (after retries are exhausted) and raise `GeminiAPIError("Gemini API unavailable after 3 attempts")`

### Step 5: Extract the reply text
- [x] Get the reply text from `response.text`, handling None case: `reply = response.text or ""`
- [x] This ensures we return an empty string if Gemini returns no text

### Step 6: Extract token counts from usage_metadata
- [x] Read the usage_metadata from the response: `usage = response.usage_metadata`
- [x] Create the usage_metadata dict mapping: `{"input_tokens": usage.prompt_token_count, "output_tokens": usage.candidates_token_count, "total_tokens": usage.total_token_count}`

### Step 7: Calculate total duration
- [x] Calculate elapsed time: `duration = time.time() - start_time`
- [x] This includes the API call(s), retry waits, and all processing time

### Step 8: Return the result dict
- [x] Return a dict with three keys: `{"reply": reply, "usage_metadata": usage_metadata_dict, "duration": duration}`
- [x] This structure matches what the tests expect and what handler.py uses

## Why This Structure Works

**The retry decorator approach:** By putting `@retry` on an internal function, tenacity automatically handles all retry logic. If `_make_api_call()` raises an exception, tenacity waits and calls it again, up to 3 times total. We don't need to write explicit retry loops.

**Duration tracking:** Starting the timer before the try/except means we capture the entire elapsed time, including all retry attempts and waits between them. This is what users experience.

**Token mapping:** The Gemini API returns token counts with names like `prompt_token_count`. We map these to `input_tokens`/`output_tokens` because that's the standard naming convention LangSmith expects for cost calculation.

**Error handling:** If all retries fail, tenacity raises the last exception it caught. We catch that and convert it to our custom `GeminiAPIError` with a clear message. The handler then turns this into a friendly user message.

## Expected Code Size
Approximately 35-40 lines including the internal function, decorators, and all error handling.
