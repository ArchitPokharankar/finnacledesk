# Requirements Verification Questions - Module 2

## Question 1: Handling the handbook text boundaries
When splitting into rules, the text for each rule should:

A) **Run from the end of its heading line to the start of the next heading, stripped of leading/trailing whitespace** (recommended)  
B) Include the heading line itself in the text  
C) Stop at the first blank line after the heading  
D) Other (please describe)

**Recommendation:** A - The docstring says "from the end of its heading to the start of the next heading", and the test checks that FIN-001's text doesn't contain "FIN-003", so each rule must stop cleanly at the next heading.

[Answer]: A. Use the given RULE_ID_PATTERN to identify headings. Extract each rule's text from the end of its heading to the beginning of the next rule heading, or the end of the handbook for the last rule. Strip leading and trailing whitespace and skip sections without a valid rule ID.

---

## Question 2: What goes into full_content for embedding
The `full_content` field should be:

A) **f"{rule_id} {title}\n\n{text}"** as the docstring specifies (recommended)  
B) Just the text without the rule ID and title  
C) The rule ID, title, and text all on one line  
D) Other (please describe)

**Recommendation:** A - The docstring explicitly says `full_content = f"{rule_id} {title}\n\n{text}"`. This format helps the embedding model understand context: it sees "FIN-001 Meals" before the meal limits.

[Answer]: A. Use f"{rule_id} {title}\n\n{text}" exactly as specified in the docstring so that the embedding contains the rule ID, title and complete rule text.

---

## Question 3: Score calculation from cosine distance
When converting ChromaDB's cosine distance to a score:

A) **score = 1 - distance, clamped to [0, 1]** (recommended)  
B) score = distance (use it directly)  
C) score = max(0, 1 - distance) only  
D) Other (please describe)

**Recommendation:** A - The docstring says "1 minus the cosine distance, kept between 0 and 1". Cosine distance is typically 0 (identical) to 2 (opposite), so 1-distance gives 1 (perfect match) to -1 (opposite). Clamping ensures we stay in [0, 1] even if distance calculations have small numerical errors.

[Answer]: A. Calculate score = 1 - cosine distance and clamp the result between 0 and 1. Return TOP_K passages in the order Chroma returns them, best match first. Return an empty list only when a successful search finds nothing. If the index has not been built, let open_collection() raise its existing error asking the user to run build_index.py. Do not catch or suppress that error in search().

---

## Question 4: Order of rule IDs in found_rule_ids()
When the reply mentions multiple rule IDs that were found, return them:

A) **In the order the reply first mentions them** (recommended)  
B) In the order they appear in the passages list (best match first)  
C) Alphabetically sorted  
D) Other (please describe)

**Recommendation:** A - The docstring says "in the order the reply first names them". This preserves the reply's narrative structure. If the reply says "Per FIN-003 and FIN-001...", we show sources in that order: FIN-003, then FIN-001.

[Answer]: A. Return only rule IDs that were actually retrieved by the search, in the order they first appear in the reply. Implement this using plain Python without any additional AI calls.

---

## Question 5: Handling duplicate mentions in found_rule_ids()
If a reply mentions the same rule ID multiple times (e.g., "FIN-001... FIN-003... FIN-001 again"):

A) **Return each ID only once, at its first mention position** (recommended)  
B) Return it multiple times in the list  
C) Count how many times each is mentioned  
D) Other (please describe)

**Recommendation:** A - The return type is `List[str]` of rule IDs, and the purpose is to build a citations list. Each source should appear once. The test shows `["FIN-001"]` not `["FIN-001", "FIN-001"]`.

[Answer]: A. Return each valid rule ID only once, preserving its first occurrence in the reply. Ignore duplicate mentions and any fabricated rule IDs that were not present in the retrieved passages.

---

## Question 6: Case sensitivity for rule ID matching
When finding rule IDs in the reply text:

A) **Match exactly as written: uppercase letters, hyphen, three digits** (recommended)  
B) Match case-insensitively (fin-001 also counts)  
C) Allow variations like "FIN 001" or "FIN001"  
D) Other (please describe)

**Recommendation:** A - The given `RULE_ID` pattern is `r"\b[A-Z]+-\d{3}\b"` which requires uppercase. The handbook uses uppercase (FIN-001), and Gemini is instructed to cite rule IDs in that format. No need to be more flexible.

[Answer]: A. Use exact case-sensitive matching according to the existing RULE_ID pattern in handbook_search.py. Only accept uppercase letters followed by a hyphen and exactly three digits.

---

## Assumptions

1. **Handbook structure is consistent:** Every rule starts with a heading matching `RULE_ID_PATTERN` (### **RULE-ID Title**). There are no rules without this pattern, and no headings that look like rules but aren't.

2. **The last rule has no next heading:** When processing the final rule (AUTO-001 in the saved handbook), its text extends to the end of the document since there's no next heading to stop at.

3. **ChromaDB query returns valid distances:** The `collection.query()` method returns distances in its `distances[0]` list, one per result, in the same order as the returned documents.

4. **TOP_K is sufficient:** Retrieving 5 passages (TOP_K = 5) is enough for most questions. We don't need pagination or dynamic k selection.

5. **Passage metadata is complete:** Each passage in ChromaDB has metadata with rule_id, title, text, and source fields, all populated during indexing.

6. **Reply text uses standard rule ID format:** Gemini, following its system instruction, cites rules as "FIN-001", "AUTO-001", etc., not as "fin001", "FIN 001", or other variants.

7. **No preprocessing of reply text needed:** We can search for rule IDs in the reply as-is, without removing markdown formatting, punctuation, or doing other cleanup.

8. **Empty search results and missing index:** Return an empty list only when a successful search retrieves no matching passages. If the handbook index has not been built, open_collection() raises a clear error asking the user to run build_index.py. The search() function must allow this error to propagate without catching or suppressing it.
