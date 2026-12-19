# Execution Plan - Module 2: RAG over the Handbook

## Overview
Implement three functions to enable retrieval-augmented generation: split the handbook into searchable passages, search for relevant passages using vector similarity, and filter cited rule IDs to prevent hallucinated sources.

## Files to Modify

### 1. `build_index.py`
**Changes:** Fill in the body of `split_into_rules(text)` function (replacing the `raise NotImplementedError`).

**What stays unchanged:**
- All imports and configuration
- `RULE_ID_PATTERN` (we use this exact pattern)
- `download_handbook()`, `clean_markdown()`, `embed_passages()`, `build_index()`, and `main()` functions
- The embedding approach (one `types.Content` per rule)
- ChromaDB storage logic

**What we add:**
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings in the text
- Extract rule_id and title from each match (groups 1 and 2)
- For each rule, extract text from end of its heading to start of next heading (or EOF)
- Strip whitespace from text
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with rule_id, title, text, full_content

### 2. `handbook_search.py`
**Changes:** Fill in the bodies of `search(question)` and `found_rule_ids(reply, passages)` functions.

**What stays unchanged:**
- All imports and configuration
- `RULE_ID` pattern constant (we use this for matching IDs in replies)
- `TOP_K` constant (how many passages to return)
- `open_collection()` and `embed_question()` helper functions
- The ChromaDB collection name and settings

**What we add to `search()`:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the ChromaDB collection (let errors propagate)
- Query collection for TOP_K results using the question vector
- For each result, extract metadata and calculate score = max(0, min(1, 1 - distance))
- Build dict for each passage with rule_id, title, text, source, and score
- Return list of passage dicts in ChromaDB's order (best first)

**What we add to `found_rule_ids()`:**
- Find all rule IDs in the reply using `RULE_ID.findall(reply)`
- Create a set of rule IDs from the passages list
- Filter reply IDs to keep only those in the passages
- Preserve order (first mention) and deduplicate
- Return filtered list

## Tests to Run

### 1. Unit tests
**Command:** `uv run pytest tests/test_module2.py`

**What it verifies:**
- 12 rules are found with valid IDs
- Each rule has correct id, title, text, and full_content
- FIN-001's text contains "2,500" but not "FIN-003"
- Search returns closest passage first with score > 0.99
- Passages are sorted best-first with scores in [0, 1]
- All required fields present in each passage
- Only found rule IDs are kept (FIN-099 filtered out)
- End-to-end test that made-up IDs don't appear in citations

### 2. Build the index
**Command:** `uv run build_index.py`

**What it verifies:**
- Handbook downloads (or uses local copy)
- Markdown is cleaned
- 12 rules are split correctly
- Each rule is embedded via Gemini
- Embeddings are stored in ChromaDB
- Output ends with "Rules indexed: 12"

### 3. Real question with valid rule
**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**What it verifies:**
- Search finds FIN-001 (the meals rule)
- Gemini receives handbook context
- Reply cites FIN-001
- Citations list includes FIN-001
- Only rules mentioned in reply appear as citations

### 4. Question asking about fake rule
**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**What it verifies:**
- Search doesn't find FIN-099 (doesn't exist)
- Reply might mention FIN-099 (since user asked about it)
- Citations list does NOT include FIN-099 (filtered out)
- This proves we don't show fabricated sources

### 5. Full system check
**Command:** `uv run check.py`

**What it verifies:**
- All environment settings exist
- Chat page works
- API endpoints return proper structure
- Gemini API responds
- Handler integrates with search correctly

## What We Will NOT Do

1. **Not modifying locked files:** The test file `tests/test_module2.py` is locked and won't be changed.

2. **Not changing given infrastructure:** Files `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, and the given helper functions in `build_index.py` and `handbook_search.py` are working and won't be modified.

3. **Not changing the embedding approach:** The download, cleaning, embedding (one Content per text), and ChromaDB storage logic in `build_index.py` are given and correct.

4. **Not adjusting TOP_K or patterns:** The constants `TOP_K`, `RULE_ID_PATTERN`, and `RULE_ID` are given and correct for this handbook.

5. **Not touching `.env`:** API keys stay there. We read them but never open, print, or modify the file.

6. **Not changing library versions:** The pinned `chromadb==1.5.9` and other dependencies are correct.

7. **Not catching the missing index error:** If the index doesn't exist, `open_collection()` raises a clear error. We let it propagate rather than catching and hiding it.

8. **Not creating extra test files:** The locked tests are comprehensive for this module.

## Implementation Order

1. **First:** Implement `split_into_rules()` - this is the foundation for everything else
2. **Second:** Test splitting by running the locked tests that check rule structure
3. **Third:** Implement `search()` - depends on the index being buildable
4. **Fourth:** Build the index with `uv run build_index.py` to verify splitting and embedding work
5. **Fifth:** Implement `found_rule_ids()` - filters the citations
6. **Sixth:** Run all tests and real questions to verify end-to-end RAG flow
7. **Seventh:** Fix any issues discovered during testing

## Estimated Scope
Three small functions:
- `split_into_rules()`: ~20-25 lines (find headings, extract text between them, build dicts)
- `search()`: ~15-20 lines (embed question, query collection, build result dicts)
- `found_rule_ids()`: ~10-15 lines (find IDs in reply, filter against passages, deduplicate)

Total: approximately 45-60 lines of implementation code.
