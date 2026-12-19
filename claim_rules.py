"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def _normalize_vendor(vendor: str) -> str:
    """Normalize a vendor name: uppercase, trim, collapse multiple spaces to one."""
    normalized = " ".join(vendor.upper().split())
    return normalized


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Build the duplicate detection set
    seen = set()
    for earlier in earlier_claims:
        normalized_vendor = _normalize_vendor(earlier["vendor"])
        seen.add((normalized_vendor, earlier["expense_date"]))
    
    # Check FIN-001: Meal limit for the employee's grade
    grade = claim["grade"]
    limit = rules["meal_limit"].get(grade)
    amount = claim["amount"]
    
    if limit is None:
        fin001_passed = False
        checked_001 = f"Grade '{grade}' has no known meal limit"
    else:
        fin001_passed = amount <= limit
        checked_001 = f"₹{amount:,.2f} against the limit of ₹{limit:,.0f} for grade {grade}"
    
    fin001_check = {
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": checked_001,
        "passed": fin001_passed
    }
    
    # Check FIN-003: 30-day submission deadline
    expense_date = date.fromisoformat(claim["expense_date"])
    age_days = (today - expense_date).days
    max_age = rules["max_age_days"]
    fin003_passed = age_days <= max_age
    
    checked_003 = f"{claim['expense_date']} is {age_days} days old; deadline is {max_age} days"
    
    fin003_check = {
        "rule_id": "FIN-003",
        "name": "Submission deadline",
        "checked": checked_003,
        "passed": fin003_passed
    }
    
    # Check FIN-008: Duplicate claim
    claim_vendor_normalized = _normalize_vendor(claim["vendor"])
    is_duplicate = (claim_vendor_normalized, claim["expense_date"]) in seen
    fin008_passed = not is_duplicate
    
    if is_duplicate:
        checked_008 = f"Duplicate found: {claim['vendor']} on {claim['expense_date']}"
    else:
        checked_008 = f"No duplicate: {claim['vendor']} on {claim['expense_date']}"
    
    fin008_check = {
        "rule_id": "FIN-008",
        "name": "Duplicate claim",
        "checked": checked_008,
        "passed": fin008_passed
    }
    
    # Create the checks list in order
    checks = [fin001_check, fin003_check, fin008_check]
    
    # Determine the decision and decided_by
    if not fin008_passed:
        # Duplicate: refuse with FIN-008
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        # Past deadline: refuse with FIN-003
        decision = "refused"
        decided_by = "FIN-003"
    elif not fin001_passed or not claim_vendor_normalized:
        # Over limit, no limit for grade, or empty vendor: manager review
        decision = "manager_review"
        decided_by = ""
    else:
        # All three checks passed and vendor is known: approved
        decision = "approved"
        decided_by = "AUTO-001"
    
    return {"decision": decision, "decided_by": decided_by, "checks": checks}
