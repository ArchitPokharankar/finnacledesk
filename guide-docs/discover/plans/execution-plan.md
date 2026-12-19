# Execution Plan - Module 3b

## Files to Change

### 1. `guard.py`
**What:** Implement `refusal_for(text: str, asker_id: str) -> dict | None`

**How:** Use a regex pattern `\b[Ee]\d{3}\b` to find all staff IDs in the message text. Compare each found ID (case-insensitive) against the asker_id. If any ID differs, return a dict with `title` and `reason`. Otherwise return None.

**Why this order:** The guard must work first so we can verify refusals happen before writing the agent.

### 2. `agent.py`
**What:** Implement `answer(session: ClientSession, text: str, asker_id: str) -> dict`

**How:** 
- Define a TypedDict state with: conversation (list of Content), reply (str), steps (list), ai_calls (int), input_tokens/output_tokens/total_tokens (int), tool_results (list), session, asker_id, tools
- Create a StateGraph with two nodes: `model_step` and `tool_step`
- `model_step`: calls `call_model()`, appends result to conversation, increments ai_calls, adds ai_step to steps, extracts reply text if present
- `tool_step`: for each tool call, calls `call_tool()`, records results, adds tool_step to steps, appends tool_reply to conversation
- Add a conditional edge from `model_step`: go to `tool_step` if tools were requested and ai_calls < 4, else END
- Add an edge from `tool_step` back to `model_step`
- Compile and invoke the graph

**Why this order:** After the guard works, the agent completes the module.

## Tests to Write

No new test files needed. The locked test file `tests/test_module3b.py` already covers:
- Guard refusing other employees' IDs
- Guard allowing own ID or no ID
- Refused messages making no AI or tool calls
- Agent calling tools then answering
- Steps in chronological order
- Token aggregation
- 4-call limit
- Two messages through the chat route

## What We Will Not Do

- **Conversation memory:** Not in scope; each message is independent in this module
- **Questions back to user:** Not in scope; the agent answers with what the tools provide
- **YAML allow-list:** Not in scope; privacy is enforced by the tool's access control, not an allow-list
- **More than these two functions:** Keep changes minimal as specified

## Order of Work

1. Implement `guard.refusal_for()` - simple regex check, ~10 lines
2. Test the guard in isolation with pytest
3. Implement `agent.answer()` - LangGraph StateGraph, ~80 lines  
4. Test the full module with pytest and ask.py commands
5. Run check.py to verify code quality
