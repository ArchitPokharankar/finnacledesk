# Module 2 Audit Trail

## Start, 2026-12-18T15:53:21Z
**Student said:**
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how retrieval-augmented generation (RAG) works, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Module 1 works: every message reaches `handle(message, asker)` in `handler.py`, which asks Gemini and shows the reply with its token counts.

In this module the desk answers Finance questions from the company's handbook instead of from Gemini's memory. A finance team must be able to check every answer, so the desk finds the handbook rules closest to the question, gives them to Gemini, and shows as sources only the rules that the search really found. A rule ID that Gemini makes up, such as FIN-099, must never appear as a source.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `build_index.py`: downloads the handbook (falling back to the saved copy in `handbook/`), cleans it, embeds each rule with Gemini (one `types.Content` per text) and stores it in Chroma. Only `split_into_rules()` is yours; it uses the given `RULE_ID_PATTERN`.

- `handbook_search.py`: `open_collection()` opens the index, and `embed_question()` turns a question into a vector. `search()` and `found_rule_ids()` are yours.

- `handler.py`: searches the handbook, gives the passages to Gemini, and uses `found_rule_ids()` to decide which rules to show as sources.

- `tests/test_module2.py`: the tests your work must pass. They use the saved handbook, a fake embedder and a throwaway index, so they need no key. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill three functions, as their docstrings describe:

1. `split_into_rules(text)` in `build_index.py`: one passage per rule, with rule_id, title, text and full_content.

2. `search(question)` in `handbook_search.py`: the TOP_K closest passages, best first, each with a score from 0 to 1.

3. `found_rule_ids(reply, passages)` in `handbook_search.py`: the rule IDs the reply names that the search found, in the order the reply first names them.

</task>

<rules>

- A rule's text runs from the end of its heading to the start of the next heading, so no rule swallows the next one.

- The score is 1 minus the cosine distance that Chroma returns, kept between 0 and 1.

- `found_rule_ids()` is plain Python: no AI call. An ID the search didn't find is never returned.

- Don't change the given helpers, the download or the embedding, and keep `chromadb` at 1.5.9 as pinned. If you think a version is wrong, check PyPI rather than your memory.

- Keys stay in `.env`; never print them.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module2.py` passes (the live test is skipped).

2. `uv run build_index.py` ends with "Rules indexed: 12".

3. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001, and its citations list only FIN-001 or other rules the reply names.

4. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099.

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the three functions; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Read the workflow, existing code (build_index.py, handbook_search.py, handler.py, tests), handbook structure, and module checklist. Created guide-docs structure and guide-state.md.

**Decision:** Starting Module 2 - implementing RAG with handbook splitting, vector search, and citation filtering. Moving to Requirements stage.

## Requirements, 2026-12-18T16:06:07Z
**Student said:** "Approve and continue."
**Done:** Moving to Requirements stage - preparing questions document.
**Decision:** Approved to proceed with Requirements stage.

## Requirements (questions answered), 2026-12-18T16:29:48Z
**Student said:** "I've answered all the questions and corrected Assumption 8 regarding missing index handling. Please continue."
**Done:** Read answers (all A with clarifications), verified consistency, wrote requirements.md covering handbook splitting, vector search with cosine similarity, and citation filtering.
**Decision:** Requirements document complete and checked against checklist.

## Execution Plan, 2026-12-18T16:37:48Z
**Student said:** "Approve and continue."
**Done:** Requirements approved. Moving to Execution Plan stage.
**Decision:** Starting Execution Plan - will specify files to modify and testing approach.

## Execution Plan, 2026-12-18T16:41:09Z
**Student said:** "Approve and continue."
**Done:** Wrote execution-plan.md specifying changes to build_index.py (split_into_rules) and handbook_search.py (search, found_rule_ids), five test commands, and what we won't do. Checked against checklist.
**Decision:** Execution Plan approved. Moving to Code Generation Plan stage.

## Code Generation Plan, 2026-12-18T16:43:47Z
**Student said:** "Approve and continue."
**Done:** Wrote code-generation-plan.md with 17 steps across 3 functions: split_into_rules (find headings, extract text between them), search (embed question, query ChromaDB, calculate scores), and found_rule_ids (filter reply IDs against passages). Verified against checklist.
**Decision:** Code Generation Plan approved. Moving to Code and Test Run stage.

## Code and Test Run, 2026-12-19T09:55:15Z
**Student said:** "Please continue from where you stopped. The unit tests have already passed with 6 passed and 1 skipped.

Now run the remaining Module 2 verification commands:

1. uv run build_index.py

2. uv run ask.py \"What is my meal limit?\" --as E012

3. uv run ask.py \"What does rule FIN-099 say?\" --as E012

4. uv run check.py

Show me the actual terminal output for each command, verify the results against checklists/module-2.md, update the test report and audit, and wait for my approval before proceeding to the Finish stage."
**Done:** Implemented all three functions (split_into_rules: 36 lines, search: 38 lines, found_rule_ids: 18 lines). Ran all tests: pytest (6 passed, 1 skipped), build_index.py (Rules indexed: 12), meal limit question (cites FIN-001 only), fake rule question (no citations for FIN-099), check.py (8/8 PASS). Wrote test report.
**Decision:** Code and tests complete. Ready for student's approval before Finish stage.

## Finish, 2026-12-19T09:59:33Z
**Student said:** "All manual done checks have passed, including the browser tests and missing index error handling. Approve and continue to the Finish stage."
**Done:** Starting Finish stage - will update guide-state.md and run key check on staged files.
**Decision:** Approved to proceed with Finish stage.

## Finish (commit), 2026-12-19T10:12:12Z
**Student said:** "Please commit with the message \"Module 2: answers from the handbook\"."
**Done:** Committed 9 files with the student's message. Commit hash: 4aa23c4.
**Decision:** Module 2 complete.
