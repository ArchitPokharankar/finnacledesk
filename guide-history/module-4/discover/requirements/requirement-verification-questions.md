# Module 4: Requirement Verification Questions

## Question 1: Duplicate detection - normalization details
When comparing vendors for duplicates, should we normalize only by removing capitals and collapsing multiple spaces into one, or should we also trim leading/trailing spaces?

A. Remove capitals, collapse multiple spaces to one, and trim leading/trailing spaces **(Recommended)**  
B. Remove capitals and collapse spaces only, keeping any leading/trailing spaces  
C. Remove capitals only, keeping all space patterns  
D. Other (please describe)

**Why recommended:** Trimming is a standard normalization step that prevents "Cafe Aroma" and "Cafe Aroma " (with trailing space) from being treated as different vendors. The tests show examples like `"Cafe  Aroma "` (with extra internal and trailing spaces) that should match `"CAFE AROMA"`.

[Answer]: A. Convert vendor names to uppercase, trim leading and trailing spaces, and collapse multiple spaces into one. Build a set of (vendor, date) pairs once from earlier_claims and perform a single lookup for each new claim.

---

## Question 2: What happens when a claim fails multiple rules?
If a claim is both past the deadline (FIN-003) and a duplicate (FIN-008), which rule should decide_by report?

A. FIN-008 (duplicate), because duplicates are checked last in the order **(Recommended)**  
B. FIN-003 (deadline), because it was checked earlier  
C. Report both rules somehow  
D. Other (please describe)

**Why recommended:** The test `test_a_duplicate_wins_over_the_deadline` explicitly checks that a claim that is both duplicate and late is decided by FIN-008, meaning duplicates take precedence. This makes sense: a duplicate is a more serious issue than being late.

[Answer]: A. Always record all three checks in order: FIN-001, FIN-003 and FIN-008. If a claim is both duplicate and late, refuse it under FIN-008. Calculate claim age using the course date minus the expense date using datetime.date. Exactly 30 days passes, while 31 days fails under FIN-003. When all three checks pass, decided_by is AUTO-001.

---

## Question 3: Empty or whitespace-only vendor names
If earlier_claims contains a claim with an empty vendor name or only spaces, and the new claim also has an empty/whitespace vendor, should this be treated as a duplicate?

A. No, treat empty/whitespace vendors as never matching duplicates **(Recommended)**  
B. Yes, empty vendors can match each other as duplicates  
C. Send to manager_review whenever vendor is empty  
D. Other (please describe)

**Why recommended:** An empty vendor name is likely a data quality issue. Two claims with missing vendor names shouldn't be assumed to be the same vendor. The normalization will make them identical strings, but logically they represent unknown vendors, not the same vendor.

[Answer]: D. Treat missing or whitespace-only vendor names as uncertain information and route them to manager_review unless a refusal rule applies. Never automatically approve an unclear claim. A claim exactly at the meal limit passes, while even one rupee over the limit goes to manager_review. A grade with no known limit also goes to manager_review.

---

## Assumptions

Based on the code, tests, and module prompt, I am making these assumptions:

1. **Date comparison is by calendar date only**: The expense_date field is a string in YYYY-MM-DD format. I'll parse it to a date object and compare it to `today` to calculate age in days. The 30-day threshold means day 30 passes, day 31 fails.

2. **Grade matching is case-sensitive**: The rule card has grades "1", "2", "3" as strings. I'll match the claim's grade field exactly against these keys. An empty grade or one not in the rule card has no known limit.

3. **Amount comparison is numeric**: The claim amount is a number (int or float). I'll compare it directly to the meal_limit value from the rule card.

4. **The checks list order matches rule order**: The three checks in the returned list will be in order: FIN-001, FIN-003, FIN-008, as shown in the test assertions.

5. **Each check's "checked" field should be human-readable**: It describes what was compared, like "₹2,501 against the limit of ₹2,500 for grade 3" or "2026-11-08 is 31 days old; deadline is 30 days". This helps a person understand why a check passed or failed.

6. **Vendor normalization is for the duplicate check only**: The original vendor name is preserved in the claim; normalization is only for comparison purposes when building and checking against the duplicate set.
