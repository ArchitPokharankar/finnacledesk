# Requirements - Module 2: RAG over the Handbook

## Goal
Implement three functions to enable retrieval-augmented generation (RAG) over the Finance handbook: split the handbook into searchable rules, find the most relevant passages for a question using vector similarity, and filter citations to show only rules the search actually found (preventing hallucinated sources like FIN-099).

## Functional Requirements

### FR1: Split the handbook into one passage per rule
**Function:** `split_into_rules(text)` in `build_index.py`

The function parses the cleaned handbook text and returns a list of dictionaries, one per rule, in handbook order. Each rule is identified by a heading that matches the given `RULE_ID_PATTERN` (e.g., "### **FIN-001 Meals**"). 

Each dict contains:
- `rule_id`: the rule identifier (e.g., "FIN-001") extracted from pattern group 1
- `title`: the rule title (e.g., "Meals") extracted from pattern group 2
- `text`: the rule's content, running from the end of its heading line to the start of the next heading (or end of document for the last rule), with leading and trailing whitespace stripped
- `full_content`: the text that will be embedded, formatted exactly as `f"{rule_id} {title}\n\n{text}"`

A rule's text must not include the next rule's heading or content (so FIN-001's text doesn't contain "FIN-003").

**Test:** Locked test `test_the_handbook_splits_into_its_12_rules` checks that 12 rules are found with valid IDs. Test `test_each_rule_has_its_id_title_and_text` verifies FIN-001 has correct title, contains "2,500", doesn't contain "FIN-003", and full_content starts with "FIN-001 Meals".

### FR2: Search for the most relevant handbook passages
**Function:** `search(question)` in `handbook_search.py`

The function takes a question string and returns a list of the TOP_K (5) most relevant handbook passages, ordered best-match-first.

The search process:
1. Convert the question to a vector using the given `embed_question()` helper
2. Open the ChromaDB collection using the given `open_collection()` helper
3. Query the collection for the TOP_K nearest neighbors using cosine distance
4. Convert each result to a dict with fields: `rule_id`, `title`, `text`, `source` (from metadata), and `score`
5. Calculate `score` as `1 - cosine_distance`, clamped to the range [0, 1] where 1 means perfect match and 0 means no match

If the index hasn't been built, `open_collection()` will raise a `FileNotFoundError` with instructions to run `build_index.py`. This error should propagate (don't catch it).

**Test:** Locked test `test_the_closest_rule_comes_first` with a fake index verifies FIN-003 comes first and has score > 0.99. Test `test_passages_are_best_first_with_all_their_fields` checks scores are descending, in [0, 1], and all required fields are present.

### FR3: Filter citations to only rules the search found
**Function:** `found_rule_ids(reply, passages)` in `handbook_search.py`

The function takes Gemini's reply text and the list of passages from search, and returns a list of rule IDs that:
- Appear in the reply (matched using the given `RULE_ID` pattern: `\b[A-Z]+-\d{3}\b`)
- Were actually found by the search (exist in the passages list)
- Are in the order the reply first mentions them
- Are deduplicated (each ID appears at most once)

This is plain Python string processing - no AI calls. If the reply mentions FIN-099 but the search only found FIN-001 and FIN-003, then FIN-099 is filtered out and never shown as a source.

**Test:** Locked test `test_only_rule_ids_the_search_found_are_kept` checks that FIN-099 is filtered out but FIN-001 is kept. Test `test_a_made_up_rule_is_never_shown_as_a_source` does an end-to-end check that made-up IDs don't appear in citations.

## Guardrails

### G1: Never let a rule swallow the next one
When splitting rules, each rule's text must stop at the next heading. If we don't do this correctly, FIN-001 could include FIN-003's content, making search results incorrect.

**Enforcement:** Use `RULE_ID_PATTERN.finditer()` to find all heading positions. For each rule, extract text from the end of its heading to the start of the next heading (or end of document).

**Test:** Locked test `test_each_rule_has_its_id_title_and_text` specifically checks that FIN-001's text doesn't contain "FIN-003".

### G2: Never show a fabricated rule ID as a source
If Gemini mentions a rule ID that the search didn't find (like FIN-099), it must not appear in the citations list. Finance teams need to verify every source, so showing fake rule IDs would break trust.

**Enforcement:** `found_rule_ids()` creates a set of rule IDs from the passages, then filters the reply's mentioned IDs to include only those in the set.

**Test:** Locked test `test_a_made_up_rule_is_never_shown_as_a_source` verifies that when the reply mentions FIN-099 but search only found FIN-001 and FIN-011, only FIN-001 appears in citations.

### G3: Score must be meaningful (0 to 1 scale)
Search scores represent confidence and are shown to users. They must be in the range [0, 1] where 1 means perfect match and 0 means no relevance. Invalid scores (negative or > 1) would confuse the confidence indicator.

**Enforcement:** Calculate `score = 1 - distance` then clamp it: `max(0, min(1, score))`. This handles any numerical edge cases from ChromaDB.

**Test:** Locked test `test_passages_are_best_first_with_all_their_fields` checks `all(0.0 <= s <= 1.0 for s in scores)`.

### G4: Don't suppress the missing index error
If the index hasn't been built, the user needs a clear error message telling them to run `build_index.py`. Catching and hiding this error would make debugging harder.

**Enforcement:** `search()` calls `open_collection()` without wrapping it in try/except. The `FileNotFoundError` from `open_collection()` propagates naturally.

**Test:** Manual verification - running `search()` before building the index should show a clear error about the missing index.

## Testing Strategy

1. **Unit tests (locked):** `tests/test_module2.py` uses the saved handbook copy, a fake embedder, and ephemeral ChromaDB collections to test splitting, searching, and citation filtering without needing API keys. All tests must pass.

2. **Index building:** `uv run build_index.py` must successfully split the handbook, embed all rules, store them in ChromaDB, and report "Rules indexed: 12".

3. **Real question tests:** 
   - `uv run ask.py "What is my meal limit?" --as E012` should cite FIN-001 and only show rules mentioned in the reply
   - `uv run ask.py "What does rule FIN-099 say?" --as E012` should not show FIN-099 in citations (since it doesn't exist)

4. **Full system check:** `uv run check.py` runs all integration checks to verify the entire RAG pipeline works end-to-end.

## Success Criteria

The implementation is complete when:
1. `uv run pytest tests/test_module2.py` shows all tests passed (live test skipped)
2. `uv run build_index.py` ends with "Rules indexed: 12"
3. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001 (and only rules the reply mentions)
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099
5. `uv run check.py` shows PASS on every line
