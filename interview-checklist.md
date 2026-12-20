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

## Your notes

1. When an employee sends a message, it goes through the FastAPI server to the handler, which first checks whether the request is allowed. The LangGraph agent then decides whether it needs to search the handbook or fetch the employee's claims. Keeping these responsibilities separate made it easier to test each part individually. For example, when I asked about my meal limit, I could see two AI calls with a handbook search between them.

2. I used RAG to make the desk answer questions using the company's finance handbook. One interesting case I tested was asking about FIN-099, a rule that doesn't exist. The found_rule_ids() function in handbook_search.py prevented it from appearing as a source, whereas a genuine rule like FIN-001 appeared correctly when I asked about meal reimbursement.

3. The agent cannot access another employee's claims because the employee ID comes from the system itself. I also added a guard that refuses such requests before making any AI calls and limited the agent to four AI calls per message. For expense claims, Gemini reads the receipt, while Python applies the rules and sends cases requiring human approval to the manager through signed links.

4. I used Tenacity in gemini_client.py to retry failed API calls. The system makes up to three attempts, waiting one second after the first failure and two seconds after the second. If Gemini is still unavailable, the chatbot displays a message explaining that it is having trouble connecting.

5. 

6. For handbook searches, I used cosine similarity to retrieve the five most relevant passages from 12 indexed rules in ChromaDB. For duplicate claims, I used a set of vendor and date pairs so that each lookup takes O(1) time on average. I also used a conditional SQL UPDATE for manager approvals, which I tested by approving EXP-0036 twice and confirming that the second attempt didn't change the decision.

7. The response time and token usage varied depending on the question. A simple question like "What is FinnacleDesk?" used 83 tokens and took 5.57 seconds, while a meal limit question involving a handbook search used 1,894 tokens and took 16.33 seconds. The second question required two AI calls, which also increased the token cost.

8.
