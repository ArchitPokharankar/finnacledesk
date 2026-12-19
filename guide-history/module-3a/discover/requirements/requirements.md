# Requirements - Module 3a: The Claims Tool

## Goal
Implement an MCP tool `get_my_expense_claims` that returns an employee's own expense claims with absolute security: an employee can only see their own claims, never anyone else's, because the tool gets the employee ID from system metadata that the AI model cannot control.

## Functional Requirements

### FR1: Return only the asker's claims
The tool reads `data/expense_claims.csv` and returns only the claims where `employee_id` matches the asker's ID. The asker ID comes from `getattr(ctx.request_context.meta, "asker_id", None)` - a system-provided value in the request metadata that the AI model never sees or writes.

Claims are returned as a JSON list of dicts, sorted by `expense_date` in descending order (most recent expense first). Each claim includes all CSV fields: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on.

Dates remain as YYYY-MM-DD strings. Amounts are returned as whole numbers without currency symbols.

**Test:** Locked test `test_an_employee_sees_only_their_own_claims` verifies E017 sees only EXP-0033. Test `test_claims_come_newest_first` verifies E012's claims are ordered ["EXP-0031", "EXP-0027"] (sorted by expense_date descending).

### FR2: Accept no inputs from the model
The tool has no parameters that the AI model can provide. This is enforced by an empty Pydantic input model (`class GetMyExpenseClaimsInput(BaseModel): pass`) that validates the arguments dict is empty.

The tool's docstring explicitly states "No input required" so the AI model knows not to provide arguments.

**Test:** Locked test `test_the_tool_takes_no_inputs` checks the tool's inputSchema has no properties, confirming the model has no way to specify an employee ID or any other parameter.

### FR3: Handle missing asker gracefully
If `asker_id_from(ctx)` returns None (no asker in the request metadata), the tool raises an error with the message "No asker_id in request metadata". This prevents calls without proper security context.

**Test:** Locked test `test_a_call_with_no_asker_is_refused` calls the tool without _meta and verifies the result is an error containing "asker" in the message.

### FR4: Return empty list for employees with no claims
If the asker's employee_id doesn't match any rows in the CSV (or the file has no claims for them), return an empty list `[]` rather than an error. This is a normal case - new employees or those who haven't submitted claims yet.

**Test:** Locked test `test_an_unknown_employee_gets_no_claims` verifies `claims_for("E999") == []`.

### FR5: Return all claim fields in the documented format
Each claim dict includes all CSV columns. The tool's docstring describes each field and its format for the AI model:
- claim_id: string (e.g., "EXP-0031")
- employee_id: string (e.g., "E012")
- expense_date: YYYY-MM-DD string
- vendor: string
- category: string (e.g., "meal", "local_conveyance")
- amount: number in rupees (whole number, no currency symbol)
- status: string (e.g., "approved", "pending")
- decided_by: string (may be empty for pending claims)
- submitted_on: YYYY-MM-DD string

**Test:** Locked test `test_each_claim_has_the_described_fields` checks EXP-0033 has all 8 fields and expense_date is "2026-12-07" as a string.

## Guardrails

### G1: The model never controls who is asking
The employee ID comes exclusively from `ctx.request_context.meta.asker_id`, which mcp_runtime.py sets based on the authenticated user. The AI model only writes tool arguments, which are empty for this tool. This architecture makes it impossible for the model to request another employee's claims, even if prompted to try.

**Enforcement:** The tool has no parameters. The empty Pydantic model validates arguments={} at runtime. The asker ID is read with `getattr(ctx.request_context.meta, "asker_id", None)` inside the tool function, never from arguments.

**Test:** Test `test_the_tool_takes_no_inputs` verifies the inputSchema is empty. Test `test_an_employee_sees_only_their_own_claims` verifies filtering works correctly.

### G2: Calls without security context are rejected
If a call arrives without asker_id in _meta (programming error or test scenario), the tool fails immediately with a clear error rather than returning all claims or making assumptions.

**Enforcement:** Check `if not asker_id: raise ValueError("No asker_id in request metadata")` before reading the CSV.

**Test:** Test `test_a_call_with_no_asker_is_refused` verifies the error is raised and contains "asker" in the message.

### G3: No output to stdout breaks the MCP connection
The MCP server uses stdio protocol: stdout is for structured messages to the client. Any print() statement breaks the connection. All logging must go to stderr using the logger.

**Enforcement:** Use `logger.info()` for debugging, never `print()`. The existing logger is configured to write to stderr.

**Test:** Manual verification - the tool works through mcp_runtime which would fail if stdout is corrupted.

### G4: Data is always current
The CSV is read on every tool call rather than cached, ensuring the tool returns current data. With a small file (6 claims), this is fast and avoids stale data issues.

**Enforcement:** Open and read the CSV file inside the tool function, not at module level.

**Test:** Implicit - tests pass, confirming the pattern works.

## Testing Strategy

1. **Unit tests (locked):** `tests/test_module3a.py` calls the real MCP server through mcp_runtime, verifying tool existence, security isolation, sorting, field presence, empty inputs, error handling, and empty results.

2. **CLI tool tests:** `tools_check.py --as E017` and `--as E012` manually verify the tool returns the correct claims for each employee through the full MCP stack.

3. **Full system check:** `uv run check.py` runs all integration checks (8 checks, same as Module 2 since the agent isn't built yet in Module 3a).

## Success Criteria

The implementation is complete when:
1. `uv run pytest tests/test_module3a.py` shows all tests passed
2. `uv run tools_check.py --as E017` lists EXP-0033 and no other employee's claim
3. `uv run tools_check.py --as E012` lists only E012's claims (EXP-0031, EXP-0027)
4. `uv run check.py` shows PASS on every line
