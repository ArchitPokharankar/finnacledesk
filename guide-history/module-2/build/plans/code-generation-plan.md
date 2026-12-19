# Code Generation Plan - Module 2: RAG over the Handbook

## File 1: `build_index.py` - Function `split_into_rules(text)`

### Step 1: Find all rule headings in the text
- [x] Use `RULE_ID_PATTERN.finditer(text)` to get all matches with their positions
- [x] This gives us match objects where group(1) = rule_id, group(2) = title, and span() = position in text

### Step 2: Build the rules list by extracting text between headings
- [x] Create an empty list `rules = []`
- [x] Convert the finditer results to a list of matches so we can iterate with index
- [x] For each match at index `i`, extract the rule_id and title from groups 1 and 2

### Step 3: Extract each rule's text content
- [x] Get the start position: `match.end()` (end of the heading line)
- [x] Get the end position: either the next match's `start()`, or `len(text)` if this is the last rule
- [x] Extract the text: `text[start:end]`
- [x] Strip leading and trailing whitespace: `rule_text = text[start:end].strip()`

### Step 4: Build the full_content for embedding
- [x] Format as specified: `full_content = f"{rule_id} {title}\n\n{rule_text}"`
- [x] This puts the rule identifier and title before the content, helping the embedding model understand context

### Step 5: Create the rule dict and add to list
- [x] Build dict: `{"rule_id": rule_id, "title": title, "text": rule_text, "full_content": full_content}`
- [x] Append to rules list

### Step 6: Return the completed rules list
- [x] Return the list of rule dicts in handbook order

## File 2: `handbook_search.py` - Function `search(question)`

### Step 7: Embed the question as a vector
- [x] Call `query_embedding = embed_question(question)` to get the question's vector representation
- [x] This uses Gemini's embedding model with RETRIEVAL_QUERY task type (matching the RETRIEVAL_DOCUMENT used for passages)

### Step 8: Open the ChromaDB collection
- [x] Call `collection = open_collection()` to get the handbook index
- [x] Don't wrap in try/except - let the FileNotFoundError propagate if index doesn't exist

### Step 9: Query for the nearest passages
- [x] Call `results = collection.query(query_embeddings=[query_embedding], n_results=TOP_K)`
- [x] ChromaDB returns a dict with keys: ids, distances, metadatas, documents
- [x] Each is a list of lists: `[[result1, result2, ...]]` - we want the inner list at index [0]

### Step 10: Build passage dicts with scores
- [x] Create empty list `passages = []`
- [x] Loop through results using indices: `for i in range(len(results["ids"][0])):`
- [x] For each result, extract: `rule_id = results["ids"][0][i]`, `distance = results["distances"][0][i]`, `metadata = results["metadatas"][0][i]`

### Step 11: Calculate score from distance
- [x] Compute `score = 1 - distance` (cosine distance to similarity)
- [x] Clamp to [0, 1]: `score = max(0, min(1, score))`
- [x] This ensures valid scores even with numerical edge cases

### Step 12: Create passage dict with all fields
- [x] Build dict: `{"rule_id": rule_id, "title": metadata["title"], "text": metadata["text"], "source": metadata["source"], "score": score}`
- [x] Append to passages list

### Step 13: Return the passages
- [x] Return the passages list (already in best-first order from ChromaDB)

## File 3: `handbook_search.py` - Function `found_rule_ids(reply, passages)`

### Step 14: Find all rule IDs mentioned in the reply
- [x] Use `RULE_ID.findall(reply)` to extract all IDs matching the pattern (e.g., FIN-001, AUTO-001)
- [x] This returns a list of IDs in the order they appear in the reply

### Step 15: Create a set of valid rule IDs from passages
- [x] Build set comprehension: `valid_ids = {p["rule_id"] for p in passages}`
- [x] This gives us the IDs the search actually found

### Step 16: Filter and deduplicate the mentioned IDs
- [x] Create empty list `found = []`
- [x] Create empty set `seen = set()` to track IDs we've already added
- [x] Loop through each ID in the reply's mentioned IDs
- [x] If the ID is in `valid_ids` and not in `seen`, add it to `found` and add to `seen`
- [x] This preserves first-mention order and deduplicates

### Step 17: Return the filtered list
- [x] Return the `found` list of rule IDs

## Why This Structure Works

**Rule splitting:** By using `finditer()` we get all heading positions at once. We can then extract text between consecutive headings, ensuring no rule swallows the next one. The last rule naturally extends to end of document.

**Full content format:** Including the rule ID and title before the text (`f"{rule_id} {title}\n\n{text}"`) helps the embedding model understand what each passage is about. When someone asks "meal limit", the embedding for "FIN-001 Meals" matches better than just the paragraph text alone.

**Vector search:** Embeddings capture semantic meaning. "What's my meal limit?" and "FIN-001 Meals ₹2,500" have similar vector representations even though they use different words. Cosine distance measures how aligned two vectors are.

**Score clamping:** Cosine distance is typically [0, 2] where 0 = identical. Converting to `1 - distance` gives us a similarity score, but numerical precision might give values slightly outside [0, 1]. Clamping ensures valid scores.

**Citation filtering:** By checking reply IDs against `valid_ids` from passages, we prevent hallucinated sources. If Gemini mentions FIN-099 but we only found FIN-001, we filter it out. The order and deduplication ensure a clean citations list.

## Expected Code Size
- `split_into_rules()`: ~20 lines (find headings, loop through matches, extract text, build dicts)
- `search()`: ~18 lines (embed question, open collection, query, loop through results, build passage dicts)
- `found_rule_ids()`: ~12 lines (find IDs in reply, build valid set, filter and deduplicate)

Total: approximately 50 lines of implementation code.
