"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Match staff IDs: E or e followed by exactly 3 digits
    staff_id_pattern = r'\b[Ee]\d{3}\b'
    found_ids = re.findall(staff_id_pattern, text)
    
    # Check each found ID against the asker's ID (case-insensitive)
    asker_upper = asker_id.upper()
    for found_id in found_ids:
        if found_id.upper() != asker_upper:
            return {
                "title": "Access denied",
                "reason": "You can only view your own expense claims and data."
            }
    
    return None
