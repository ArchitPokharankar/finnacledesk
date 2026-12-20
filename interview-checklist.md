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

## Your notes

1. When an employee asks a question, it first goes through the FastAPI server and a security check. The LangGraph agent then decides whether it needs to search the handbook or fetch the employee's claims. Keeping these parts separate made debugging easier because I could see exactly which step was responsible for a particular response.

2. I checked the answers against the finance handbook and verified whether the citations actually existed. For example, when I asked about FIN-099, the system correctly excluded it from the sources since no such rule existed. In the final evaluation, all 14 cases passed, with no hallucinations observed across the five answer-based cases.

3. An employee cannot access someone else's claims because the system provides the employee ID directly to the tool. I also restricted the agent to four AI calls per message to avoid unnecessary execution. For financial decisions, Gemini reads the receipt, Python checks the rules, and a manager handles claims that require manual approval through signed links.

4. I used Tenacity in gemini_client.py to handle temporary API failures. The system makes a maximum of three attempts, waiting one second after the first failure and two seconds after the second. If all three attempts fail, the user receives a message explaining that the service is having trouble connecting.

5. Depending on the question, Gemini receives the employee's message, relevant handbook passages, receipt information or their own claim details. We used fictional employee data throughout the workshop and kept our API keys in .env. The employee's identity is taken from the system so that changing the wording of a question cannot give someone access to another employee's records.

6. I used ChromaDB to find the five most relevant passages from 12 handbook rules using cosine similarity. For duplicate claims, I stored vendor names and expense dates as pairs in a Python set, which allows an average lookup time of O(1). I also used a conditional SQL UPDATE to ensure that approving the same claim twice would only record the first decision.

7. A simple question like "What is FinnacleDesk?" consumed 83 tokens and took 5.57 seconds, whereas a meal limit question involving a handbook search consumed 1,894 tokens and took 16.33 seconds. The final evaluation report showed an estimated cost of $0.0090 for the complete run and a median recorded latency of 3.73 seconds per case. Replay mode allowed us to repeat the evaluations without spending additional API credits.

8. We started with a partially completed application in each module and used Kiro to build the missing functionality. I reviewed the requirements, made decisions about the implementation, tested the results and maintained Git tags for each module. One recommendation I rejected was using "Yes, file it" in the evaluation scenarios because the recorded responses required the exact confirmation text "yes".
