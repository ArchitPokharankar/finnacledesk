# Requirements Verification Questions - Module 3a

## Question 1: How to read the claims CSV file
The tool should read expense claims from data/expense_claims.csv by:

A) **Using Python's csv.DictReader to read the file each time the tool is called** (recommended)  
B) Loading the CSV once at server startup and caching it in memory  
C) Using pandas to read and filter the data  
D) Other (please describe)

**Recommendation:** A - Simple and reliable. The file is small (6 claims), so reading it each time is fast. This matches the pattern in the existing code which doesn't cache data. No need for pandas as an extra dependency.

[Answer]: Read the CSV file on every call. The file is small, and this ensures the returned data is always current.

---

## Question 2: What to return when an employee has no claims
If the asker has no claims in the CSV, the tool should return:

A) **An empty list []** (recommended)  
B) An error message  
C) A JSON object with a "message" field explaining no claims exist  
D) Other (please describe)

**Recommendation:** A - The test expects `claims_for("E999") == []` for unknown employees. An empty list is clean and easy for the AI model to understand ("You have no expense claims yet").

[Answer]: Return an empty list if the employee has no claims or is not present in the claims file.

---

## Question 3: Sorting order for newest first
"Newest first" means sorting by which field?

A) **submitted_on (when the claim was submitted), descending** (recommended)  
B) expense_date (when the expense occurred), descending  
C) claim_id (EXP-0031 comes after EXP-0027), descending  
D) Other (please describe)

**Recommendation:** A - The test expects E012's claims as ["EXP-0031", "EXP-0027"], and EXP-0031 was submitted on 2026-12-02 while EXP-0027 was submitted on 2026-11-21. This confirms sorting by submitted_on descending.

[Answer]: Sort claims by expense_date in descending order, so the most recent expense appears first.

---

## Question 4: Empty input validation
To ensure the tool accepts no inputs, we should:

A) **Create an empty Pydantic model: `class GetMyExpenseClaimsInput(BaseModel): pass`** (recommended)  
B) Not create any input model at all  
C) Create a model with optional parameters only  
D) Other (please describe)

**Recommendation:** A - Following the pattern from search_handbook which has SearchHandbookInput. An empty Pydantic model explicitly documents "this tool takes no inputs" and validates that the arguments dict is empty.

[Answer]: Use an empty Pydantic model that accepts no input fields. Read the employee identity exclusively from request metadata (_meta) using getattr(ctx.request_context.meta, "asker_id", None). Return only that employee's claims.

---

## Question 5: Error message when asker is missing
When `asker_id_from(ctx)` returns None, the error should say:

A) **"Cannot retrieve claims: no asker ID in request metadata"** (recommended)  
B) "Unauthorized"  
C) "Missing employee_id parameter"  
D) Other (please describe)

**Recommendation:** A - Clear and specific. The test checks that "asker" appears in the error message (case-insensitive). This message explains what's missing and where it should come from.

[Answer]: Raise an error with the message "No asker_id in request metadata".

---

## Question 6: Format of returned dates
CSV dates like "2026-12-07" should be returned as:

A) **Strings in YYYY-MM-DD format, unchanged from the CSV** (recommended)  
B) Date objects serialized by json.dumps  
C) ISO 8601 datetime strings with time  
D) Other (please describe)

**Recommendation:** A - The test expects `claim["expense_date"] == "2026-12-07"` as a string. The description should tell the model dates are YYYY-MM-DD strings. Keep them as strings for simplicity.

[Answer]: Keep dates as strings in YYYY-MM-DD format. Return every column from data/expense_claims.csv. Keep an empty decided_by field as an empty value. Return amounts as whole numbers without the ₹ symbol.

---

## Assumptions

1. **CSV file location is fixed:** The CSV is at `data/expense_claims.csv` relative to the project root. We use `Path(__file__).parent.parent / "data" / "expense_claims.csv"` to find it from the server module.

2. **CSV structure is stable:** The CSV has headers: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on. All rows have all fields (no missing values to handle).

3. **Amount is a numeric string:** The CSV has amounts like "4200" as strings. We can return them as-is or convert to numbers. Returning as strings is simpler and matches "amounts in rupees" in the description.

4. **No concurrent modification:** The CSV file is read-only during tool execution. We don't need file locking.

5. **Employee IDs are case-sensitive:** "E017" is different from "e017". The CSV uses uppercase format (E012, E017, etc.).

6. **Status values are known:** The CSV has status values like "approved" and "pending". We return them as-is without validation.

7. **decided_by can be empty:** Some claims (like pending ones) have an empty decided_by field. This is normal and we return it as an empty string.

8. **Tool description fits FastMCP constraints:** The docstring becomes the tool description. We keep it concise and clear for the AI model, explaining the return format and explicitly stating "no input required".
