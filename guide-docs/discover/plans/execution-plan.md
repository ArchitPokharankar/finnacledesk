# Execution Plan - Module 3a: The Claims Tool

## Overview
Add the `get_my_expense_claims` tool to the MCP server, following the security pattern where the system (not the AI model) controls who is asking, ensuring employees can only see their own expense claims.

## Files to Modify

### 1. `finnacle_mcp_server/server.py`
**Changes:** Add the `get_my_expense_claims` tool after the `search_handbook` tool.

**What stays unchanged:**
- All existing imports and configuration
- The `mcp = FastMCP("finnacle")` server instance
- The `asker_id_from(ctx)` helper function
- The existing `search_handbook` tool and its input model

**What we add:**
- `GetMyExpenseClaimsInput` - empty Pydantic model (no fields)
- `get_my_expense_claims()` function decorated with `@mcp.tool()`
- Logic to read CSV, filter by asker's employee_id, sort by expense_date descending
- Error handling for missing asker_id
- Docstring describing return format for the AI model

## Tests to Run

### 1. Unit tests
**Command:** `uv run pytest tests/test_module3a.py`

**What it verifies:**
- Tool exists in MCP server's tool list
- E017 sees only EXP-0033 (their own claim)
- E012 sees only their claims (EXP-0031, EXP-0027) in correct order
- Each claim has all 8 required fields
- expense_date is "2026-12-07" as a string
- Tool has no input parameters (empty inputSchema)
- Call without asker_id in _meta fails with error containing "asker"
- Unknown employee E999 gets empty list []

### 2. Manual tool test for E017
**Command:** `uv run tools_check.py --as E017`

**What it verifies:**
- Tool is callable through the full MCP stack
- Returns 1 claim for E017
- Shows EXP-0033 details
- No claims from other employees appear

### 3. Manual tool test for E012
**Command:** `uv run tools_check.py --as E012`

**What it verifies:**
- Returns E012's 2 claims
- Claims are EXP-0031 and EXP-0027
- Sorted by expense_date descending (newest first)
- All claim fields are present and formatted correctly

### 4. Full system check
**Command:** `uv run check.py`

**What it verifies:**
- All environment settings exist
- Chat page serves correctly
- API endpoints return proper structure
- Gemini API responds
- Handler integrates correctly
- Handbook index exists
- LangSmith tracing configured
- (8 checks total, same as Module 2 since agent isn't built yet)

## What We Will NOT Do

1. **Not modifying locked files:** The test file `tests/test_module3a.py` is locked and won't be changed.

2. **Not changing given infrastructure:** Files `mcp_runtime.py`, `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, and the CSV data files are given and working.

3. **Not caching data:** We read the CSV on every call rather than loading it once at startup, keeping the implementation simple and ensuring current data.

4. **Not using pandas:** The CSV is small (6 rows), so Python's built-in csv module is sufficient. No need for extra dependencies.

5. **Not touching library versions:** The pinned `mcp==1.30.0` and other dependencies are correct and recent.

6. **Not creating extra test files:** The locked tests are comprehensive for this module.

7. **Not building the agent yet:** This is Module 3a - just the tool. Module 3b will build the agent that decides when to call it. The chat page won't use this tool yet.

8. **Not changing the asker_id_from pattern:** We use the existing helper function exactly as `search_handbook` does.

## Implementation Order

1. **First:** Create the empty Pydantic input model `GetMyExpenseClaimsInput`
2. **Second:** Define the tool function with `@mcp.tool()` decorator and docstring
3. **Third:** Add logic to read asker_id and validate it's present
4. **Fourth:** Read and parse the CSV file
5. **Fifth:** Filter claims by employee_id matching asker_id
6. **Sixth:** Sort claims by expense_date descending
7. **Seventh:** Return as JSON string using `json.dumps()`
8. **Eighth:** Test with pytest and tools_check.py

## Estimated Scope
One tool function of approximately 25-35 lines:
- Empty Pydantic model (2 lines)
- Function signature and decorator (2-3 lines)
- Docstring (8-10 lines)
- Asker ID validation (3-4 lines)
- CSV reading and filtering (8-10 lines)
- Sorting and JSON serialization (2-3 lines)
