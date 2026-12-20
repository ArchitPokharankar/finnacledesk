# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. FinnacleDesk uses FastAPI, a message handler, a security guard, a LangGraph agent and MCP tools. The agent decides which tool to call and generates a response using the retrieved information. During my meal limit test, the agent made two AI calls with one handbook search between them and cited FIN-001.

2. I implemented Retrieval-Augmented Generation (RAG) to generate answers using the company's finance handbook. The found_rule_ids() function in handbook_search.py ensures that only rule IDs retrieved by the search are displayed as citations. During testing, FIN-001 was correctly cited for meal reimbursement, while the fabricated FIN-099 was excluded from the sources.

3. I implemented the get_my_expense_claims MCP tool to ensure employees can only access their own expense claims. The tool accepts no employee ID from the AI model and retrieves the asker's identity from system-provided request metadata (_meta). During testing, E017 received only EXP-0033, while E012 received only their two claims. In Module 3B, I added a guard that rejects messages containing another employee's ID before any AI or tool call, including lowercase IDs such as e012. I also implemented a maximum limit of four AI calls per message to prevent endless execution and unnecessary costs.In Module 4, I implemented decide_claim() in claim_rules.py to ensure that claim decisions are made entirely through Python rules. Gemini only extracts receipt information and cannot directly approve claims. For example, a claim exceeding the employee's meal limit by even ₹1 is sent for manager review. In Module 5, I implemented human-in-the-loop approval using HMAC-SHA256 signed links. Claims requiring manager review can only be decided through a valid approval or rejection link. Modified and expired links are rejected.

4. In gemini_client.py, I implemented an automatic retry mechanism using Tenacity with exponential backoff. If the Gemini API fails, the system makes a maximum of 3 attempts, waiting 1 second and then 2 seconds between attempts. If all attempts fail, it raises GeminiAPIError, which handler.py converts into a user-friendly error message.

5.

6. I used vector embeddings and cosine similarity to retrieve the 5 most relevant passages from 12 indexed handbook rules stored in ChromaDB. I also used Python sets to validate rule IDs and eliminate duplicate citations with an average lookup complexity of O(1). A list preserves the order in which valid rules appear in the response. I used a Python set containing normalized (vendor, date) pairs to detect duplicate claims under FIN-008. Building the set takes O(n) time, while checking for a duplicate takes O(1) on average. Vendor names are normalized by ignoring capitalization and extra spaces. I used a single conditional SQL UPDATE to ensure that only the first manager decision is recorded. During testing, the first approval of EXP-0036 was successful, while the second attempt returned "Decision already recorded" without changing the claim.

7. I used Gemini's usage_metadata to track the actual token consumption and measured the total response time. When I asked "What is FinnacleDesk?", the model consumed 44 input tokens and 39 output tokens, making a total of 83 tokens in 5.57 seconds. The monetary cost depends on the model's token pricing and can be monitored through LangSmith once tracing is working.
8.
