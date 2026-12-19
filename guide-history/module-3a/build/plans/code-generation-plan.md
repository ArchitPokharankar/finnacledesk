# Code Generation Plan - Module 3a: The Claims Tool

## File: `finnacle_mcp_server/server.py`

### Step 1: Create the empty input model
- [x] Add `class GetMyExpenseClaimsInput(BaseModel): pass` after the SearchHandbookInput class
- [x] This model accepts no fields, ensuring the AI model cannot provide any arguments

### Step 2: Define the tool function with decorator
- [x] Add `@mcp.tool()` decorator
- [x] Define function: `def get_my_expense_claims(ctx: Context) -> str:`
- [x] The only parameter is `ctx: Context` (no user-provided inputs)

### Step 3: Write the tool's docstring for the AI model
- [x] Start with: "Get your expense claims."
- [x] State: "No input required."
- [x] Describe return format: "Returns: a JSON list of your expense claims, newest first (by expense_date)."
- [x] List each field with format:
  - claim_id (string, e.g., EXP-0031)
  - employee_id (string, e.g., E012)
  - expense_date (YYYY-MM-DD string)
  - vendor (string)
  - category (string, e.g., meal, local_conveyance, client_entertainment)
  - amount (number in rupees, whole number)
  - status (string, e.g., approved, pending)
  - decided_by (string, may be empty)
  - submitted_on (YYYY-MM-DD string)

### Step 4: Get and validate the asker ID
- [x] Call `asker_id = asker_id_from(ctx)` to read who is asking from metadata
- [x] Check if asker_id is None: `if not asker_id:`
- [x] If None, raise: `raise ValueError("No asker_id in request metadata")`
- [x] Log the call: `logger.info("get_my_expense_claims called by %s", asker_id)`

### Step 5: Set up CSV file path
- [x] Import Path from pathlib at the top (already imported)
- [x] Calculate path: `csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] This navigates from server.py up to project root, then into data/

### Step 6: Read and filter the CSV
- [x] Import csv at the top
- [x] Open the file: `with open(csv_path, "r", encoding="utf-8") as f:`
- [x] Create DictReader: `reader = csv.DictReader(f)`
- [x] Filter for asker's claims: `claims = [row for row in reader if row["employee_id"] == asker_id]`
- [x] This creates a list of dicts where each dict is one claim row

### Step 7: Sort claims by expense_date descending
- [x] Sort the list: `claims.sort(key=lambda c: c["expense_date"], reverse=True)`
- [x] This puts the most recent expense date first

### Step 8: Convert amounts to integers
- [x] Loop through claims: `for claim in claims:`
- [x] Convert amount field: `claim["amount"] = int(claim["amount"])`
- [x] This changes string "4200" to integer 4200 (whole number without currency)

### Step 9: Return as JSON
- [x] Return: `return json.dumps(claims, ensure_ascii=False)`
- [x] json.dumps converts the list of dicts to a JSON string
- [x] ensure_ascii=False preserves any Unicode characters in vendor names

## Why This Structure Works

**Empty Pydantic model:** By having a model with no fields, we explicitly validate that arguments={} at runtime. If someone tries to pass arguments, Pydantic will reject them.

**Context parameter only:** The function signature `(ctx: Context)` with no other parameters means the AI model has no way to provide input. The Context gives us access to request metadata, which the desk controls.

**Metadata for security:** The asker_id comes from `ctx.request_context.meta.asker_id`, set by mcp_runtime.py based on the authenticated user. The AI model never sees or writes this value, so it can't bypass the security check.

**CSV filtering:** `row["employee_id"] == asker_id` ensures we only return claims for the requesting employee. If the employee has no claims, the list comprehension returns [].

**Sorting by expense_date:** The test expects ["EXP-0031", "EXP-0027"] for E012. Looking at the CSV, EXP-0031 has expense_date 2026-12-02 and EXP-0027 has 2026-11-20, so descending sort by expense_date gives us the right order.

**Integer amounts:** The requirement says "amounts as whole numbers without ₹ symbol". Converting "4200" to 4200 gives us a JSON number, which the AI model can easily understand and work with.

**JSON return:** MCP tools return strings. We use json.dumps() to serialize the Python list to JSON format, which the MCP protocol sends back to the desk.

## Expected Code Size
Approximately 30-35 lines:
- Empty Pydantic model (2 lines)
- Function decorator and signature (2 lines)
- Docstring (10-12 lines describing format)
- Asker validation and logging (4 lines)
- CSV path and reading (5-6 lines)
- Sorting (1 line)
- Amount conversion loop (2-3 lines)
- JSON return (1 line)
