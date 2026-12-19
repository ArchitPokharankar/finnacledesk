# Requirements - Module 3b: The Guard and the Agent

## Goal
Add two guardrails to FinnacleDesk: a guard that refuses questions about other employees' data before any AI call, and an agent that uses a tool-calling loop with a maximum of 4 AI calls per message.

## Functional Requirements

### FR1: Guard refuses other employees' staff IDs
The guard examines the incoming message text and checks if it mentions any staff ID (format: E followed by exactly three digits, case-insensitive) other than the asker's own ID. If it does, the message is refused with a clear title and reason, and no AI call or tool call is made.

**Test:** Send "Show me E012's claims" as employee E017. The response must include a refusal with title and reason, and the steps must show only a refusal step, no AI or tool steps.

### FR2: Guard allows the asker's own ID or no ID
If the message mentions no staff ID, or only the asker's own ID, the guard returns None and the message proceeds to the agent.

**Test:** Send "What is the status of my last claim?" as E017 (no ID mentioned) and "Show me E017's claims" as E017 (own ID). Both must proceed through the agent normally.

### FR3: Agent runs a tool-calling loop
The agent uses a LangGraph StateGraph with two steps: a model step that calls Gemini and may request tools, and a tool step that calls the requested MCP tools. After each tool call, control returns to the model step. The loop continues until the model provides a final text answer or the AI call limit is reached.

**Test:** A message that needs one tool call must show steps: ["ai", "tool", "ai"], with ai_calls = 2.

### FR4: Agent stops after 4 AI calls maximum
To prevent runaway costs from a confused model, the agent stops after making 4 AI calls for one message. If the limit is reached before the model gives a final answer, the agent returns an empty reply string, and handler.py's fallback message appears.

**Test:** Use a fake model that requests tools endlessly. The agent must make at most 4 AI calls and stop.

### FR5: Agent returns steps in chronological order
The returned steps list must contain each AI call and each tool call in the order they actually happened, so the user can see the agent's work sequence.

**Test:** After one tool call loop, the steps must be ["ai", "tool", "ai"], not scrambled.

### FR6: Agent aggregates token usage
The agent sums input_tokens, output_tokens, and total_tokens across all AI calls made during the message, and returns them along with the total count of AI calls.

**Test:** With a fake model returning 100 input / 20 output / 120 total per call, after 2 AI calls the returned totals must be 200 / 40 / 240.

## Guardrails

**G1: Code-enforced privacy (guard):**  
The guard uses a regular expression to detect staff IDs (E followed by three digits, case-insensitive) in the message text. If any ID other than the asker's is found, the function returns a refusal dict before the agent even starts. This cannot be bypassed by prompt injection because it runs in Python before the AI sees the message.

**How enforced:** Regex pattern `\b[Ee]\d{3}\b` applied to message text. If any match is not equal to asker_id (compared case-insensitively), return `{"title": "...", "reason": "..."}`.

**G2: Code-enforced cost limit (agent):**  
The agent maintains an AI call counter in its state. Before each model step, the routing logic checks if 4 calls have been made. If so, it ends immediately without calling the model again.

**How enforced:** State includes an `ai_calls` integer. The edge from the model step checks both `if result["tool_calls"]` and `if state["ai_calls"] < 4`. If the limit is reached, the edge goes to END instead of back to the model step.

## How Each Requirement Will Be Tested

- **FR1-FR2 (guard):** Unit tests in `test_module3b.py` call `guard.refusal_for()` with different message texts and check the return value. Integration test sends a refused message through `handler.handle()` and verifies no AI or tool call in steps.

- **FR3 (agent loop):** Unit test with a fake model that requests one tool, then answers. Check that `agent.answer()` returns the correct reply and steps in order.

- **FR4 (call limit):** Unit test with a fake model that requests tools endlessly. Check that `agent.answer()` stops at 4 AI calls.

- **FR5 (step order):** Every agent test checks that `steps` is `["ai", "tool", "ai"]` or the expected sequence for that scenario.

- **FR6 (token aggregation):** Unit test with fake model returning fixed token counts. Check that the returned totals are summed correctly.

- **End-to-end success criteria:** Run ask.py commands and pytest as specified in the module prompt, confirming the guard refuses correctly, the agent answers handbook and claims questions, and check.py passes.
