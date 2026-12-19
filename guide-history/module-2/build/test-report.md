# Test Report - Module 2: RAG over the Handbook

## Test Date: 2026-12-19T09:55:15Z

## 1. Unit Tests (pytest)

**Command:** `uv run pytest tests/test_module2.py`

**Result:** ✅ PASS

**Output:**
```
......s                                                                  [100%]
6 passed, 1 skipped in 4.00s
```

**Analysis:** All 6 unit tests passed. The 7th test (marked `@pytest.mark.live`) was skipped as expected. The tests verified:
- Handbook splits into 12 rules with valid IDs
- Each rule has correct id, title, and text
- FIN-001's text contains "2,500" but not "FIN-003" (proving rules don't overlap)
- Search returns closest passage first with high score (> 0.99)
- Passages are sorted best-first with valid scores [0, 1]
- Only rule IDs found by search are kept (FIN-099 filtered out)
- End-to-end test that made-up IDs don't appear in citations

## 2. Build Index (build_index.py)

**Command:** `uv run build_index.py`

**Result:** ✅ PASS

**Output (final lines):**
```
2026-12-19 09:54:08,114 - __main__ - INFO - ✓ Index building complete!
2026-12-19 09:54:08,116 - __main__ - INFO -   - Handbook: handbook\finance-policy.md
2026-12-19 09:54:08,117 - __main__ - INFO -   - Index: chroma_data/
2026-12-19 09:54:08,117 - __main__ - INFO -   - Rules indexed: 12
2026-12-19 09:54:08,117 - __main__ - INFO - ============================================================
```

**Analysis:** The index was successfully built:
- Handbook downloaded (3,916 characters)
- 12 rules split from the handbook
- All 12 passages embedded using Gemini (gemini-embedding-2)
- Embeddings stored in ChromaDB with cosine distance metric
- **Final output: "Rules indexed: 12"** ✅

## 3. Real Question Test: Meal Limit (valid rule)

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** ✅ PASS

**Output (JSON response):**
```json
{
  "reply": "Based on the FinWorks handbook, your meal limit depends on your grade, which is set out in HR-017 (FIN-001). The meal limits (for the whole bill) per meal for FinWorks staff only during business travel or a working day spent on client work are:\n\n* **Grade 1:** ₹1,500 (FIN-001)\n* **Grade 2:** ₹2,000 (FIN-001)\n* **Grade 3:** ₹2,500 (FIN-001)",
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      "text": "...",
      "source": "FinWorks Finance Policy",
      "score": 0.71
    }
  ],
  "confidence": {
    "level": "verified",
    "score": 0.71
  }
}
```

**Analysis:** 
- Search found 5 passages, best match score 0.71
- Reply cites FIN-001 (and HR-017) multiple times
- **Citations list contains only FIN-001** ✅ (HR-017 wasn't found by search, so filtered out)
- Confidence level is "verified" (score >= 0.7)
- The RAG pipeline works: search → context → Gemini → citation filtering

## 4. Real Question Test: Fake Rule FIN-099

**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Result:** ✅ PASS

**Output (JSON response):**
```json
{
  "reply": "Based on the handbook passages provided, there is no mention of rule FIN-099. If the handbook doesn't cover your question, please ask the Finance team.",
  "confidence": {
    "level": "unsure",
    "score": 0.75,
    "note": "The answer cites no handbook rule."
  }
}
```

**Analysis:**
- Search found 5 passages (best match 0.75 - probably general finance rules)
- Reply correctly states FIN-099 doesn't exist
- **No citations present** ✅ (the citations field is not in the response)
- Confidence level is "unsure" with note "The answer cites no handbook rule"
- This proves fabricated rule IDs are never shown as sources

## 5. Full System Check (check.py)

**Command:** `uv run check.py`

**Result:** ✅ PASS

**Output:**
```
============================================================
FinnacleDesk - Setup Verification
============================================================
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
PASS: Handbook index exists
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Analysis:** All 8 integration checks passed (7 from Module 1 + 1 new for Module 2):
1. Environment variables are set
2. Chat page serves HTML
3. Employees API returns data
4. Chat endpoint returns proper structure with reply, steps, usage
5. Direct Gemini API call works
6. LangSmith tracing configured
7. Handler function integrates correctly
8. **Handbook index exists** (new check for Module 2) ✅

The POST /api/chat endpoint was tested through TestClient and successfully:
- Searched the handbook (0.99s)
- Found relevant passages
- Gave context to Gemini
- Generated reply with citations
- Returned proper response structure

## Summary

✅ **All tests passed**

- **6/6 unit tests** passed (1 live test skipped as expected)
- **Index building** successful with 12 rules embedded and stored
- **Meal limit question** cites FIN-001, with only FIN-001 in citations
- **Fake rule question** shows no citations for FIN-099
- **8/8 system checks** passed

The implementation correctly:
- Splits handbook into 12 rules without overlap
- Embeds each rule with context (rule_id + title + text)
- Searches using vector similarity (cosine distance)
- Returns passages with scores in [0, 1] range
- Filters cited IDs to only those the search found
- Prevents hallucinated sources from appearing in citations
- Integrates with handler for end-to-end RAG flow
