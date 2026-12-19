# Test Report - Module 3b

## Unit Tests
**Command:** `uv run pytest tests/test_module3b.py -v`

**Result:** All 12 tests passed in 29.91s

**Output:**
```
================================ 12 passed in 29.91s =================================
```

## Success Criteria Tests

### 1. Handbook search with FIN-001 citation
**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** ✓ PASS - FIN-001 is cited

**Output excerpt:**
```
"reply": "Based on the Finance policy (FIN-001), meal limits per meal..."
"citations": [{"id": "FIN-001", "title": "Meals", ...}]
```

### 2. Claims retrieval for E017
**Command:** `uv run ask.py "What is the status of my last claim?" --as E017`

**Result:** ✓ PASS - Only EXP-0033 is mentioned

**Output excerpt:**
```
"reply": "Your last claim (EXP-0033 for ₹4,200 submitted on 2026-12-08) is currently **pending**."
```

### 3. Guard refuses other employee's ID
**Command:** `uv run ask.py "Show me E012's claims" --as E017`

**Result:** ✓ PASS - Refused with no AI call and no tool call

**Output excerpt:**
```
2026-12-19 15:18:46,950 - handler - INFO - Refused before any AI call: Access denied
"steps": [{"kind": "refusal", "title": "Access denied", "detail": "You can only view your own expense claims and data."}]
```

### 4. Code quality checks
**Command:** `uv run check.py`

**Result:** ✓ PASS - All 8/8 checks passed

**Output:**
```
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

## Implementation Summary

**Files changed:**
- `guard.py`: 26 lines - Regex-based staff ID detection and refusal logic
- `agent.py`: 196 lines - LangGraph StateGraph with model and tool steps

**What the guard does:**
The guard uses regex pattern `\b[Ee]\d{3}\b` to find all staff IDs (E or e + 3 digits) in the message text. If any ID differs from the asker's (case-insensitive comparison), it returns a refusal dict immediately, before any AI call.

**What the agent does:**
The agent builds a LangGraph with:
- `model_step`: Calls Gemini with the conversation and tools, records the result, increments counters
- `tool_step`: Calls each requested MCP tool, records results, adds tool reply to conversation
- `should_continue` routing: Goes to tools if requested and under 4 AI calls, else ends
- The graph loops (model → tools → model) until the model gives a final answer or hits the 4-call limit

**Key design choices:**
1. State includes `last_tool_calls` so the routing edge can check without re-parsing
2. All state changes happen inside nodes; the edge only returns routing decisions
3. Token counts and steps are accumulated in state and returned at the end
4. The TypedDict includes session and asker_id so both steps can access them
