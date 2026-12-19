# Requirements Verification Questions - Module 3b

## Question 1: Staff ID pattern matching
When checking if a message names another employee's staff ID, should the guard match only the exact format "E" + three digits (like E012), or should it also match variations like "E12" (without leading zero)?

**Options:**
A. Match only E + exactly three digits (E012, E017, etc.)  
B. Match E + one to three digits (E12, E012, etc.)  
C. Match E + two or more digits  
D. Other (please describe)

**Recommended:** A - The employee CSV shows all IDs have exactly three digits, so we should match that format precisely.

[Answer]:

---

## Question 2: Handling staff IDs in context
If the message is "E012 submitted their claim yesterday, what's the status of mine?", should the guard refuse because E012 is mentioned, or allow it because the question is about the asker's own claims?

**Options:**
A. Refuse any message that mentions another employee's ID, regardless of context  
B. Allow if the question is ultimately about the asker's own data  
C. Refuse only if the message asks for specific data about the other employee  
D. Other (please describe)

**Recommended:** A - The brief says "a question about another employee's claims is refused before any AI call", and simpler is safer. If E012 is mentioned and it's not the asker, refuse.

[Answer]:

---

## Question 3: Multiple staff IDs in one message
If a message contains multiple staff IDs (e.g., "Compare E012's claims with E013's"), should the guard:

**Options:**
A. Refuse if any ID other than the asker's is mentioned  
B. Refuse only if all IDs are different from the asker  
C. Allow if at least one ID is the asker's  
D. Other (please describe)

**Recommended:** A - Consistent with Question 2's recommendation: any mention of another employee's ID triggers refusal.

[Answer]:

---

## Question 4: Agent loop limit behavior
When the agent reaches 4 AI calls without getting a final answer, should it:

**Options:**
A. Return an empty reply string and let handler.py's fallback message appear  
B. Return the last thing the model said, even if it's incomplete  
C. Return a specific message like "I couldn't complete that request"  
D. Other (please describe)

**Recommended:** A - The task says return `reply: ""` if stopped at the limit. The handler already has a fallback: "I couldn't answer that here. Please contact the Finance team."

[Answer]:

---

## Question 5: Tool call error handling
If a tool call fails (raises an exception), should the agent:

**Options:**
A. Pass the error back to the model and let it decide what to do next  
B. Stop immediately and return an error message  
C. Skip that tool and continue with other tool calls the model requested  
D. Other (please describe)

**Recommended:** A - The given `tool_step()` already handles exceptions by showing them in the step detail. The model can see the error and try another approach or give up.

[Answer]:

---

## Question 6: LangGraph state structure
Which fields should the agent's state TypedDict contain?

**Options:**
A. Only conversation, reply, steps, and counters (ai_calls, tokens, tool_results)  
B. Add session and asker_id to state so they're available in every node  
C. Add tools list to state to avoid re-fetching  
D. Other (please describe)

**Recommended:** B - `session` and `asker_id` are needed in both the model step and tool step. Including them in state is cleaner than using closures or global variables. The tools list can also go in state since it's fetched once at the start.

[Answer]:

---

## Assumptions

1. **Case-insensitive matching:** The guard should detect both "E012" and "e012" as staff IDs, since people type in different cases.

2. **Staff ID format:** All employee IDs follow the pattern of one letter 'E' followed by exactly three digits (E012, E017, etc.), based on the employees.csv file.

3. **No partial tool results:** If the agent stops at the 4-call limit while the model is requesting more tools, we don't execute those final tool requests - we just stop.

4. **Steps recorded in real time:** Each AI call and tool call is appended to the steps list as it happens, maintaining chronological order.

5. **Token counting:** We sum input_tokens, output_tokens, and total_tokens across all AI calls made during one message.

6. **LangGraph version:** We're using langgraph 1.2.16 as pinned. The StateGraph API for this version uses `add_node()`, `add_edge()`, and `add_conditional_edges()`.
