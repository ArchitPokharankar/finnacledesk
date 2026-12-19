# Code Generation Plan - Module 3b

## Step 1: Implement guard.refusal_for()
- [x] Import `re` module for regex matching
- [x] Define regex pattern `\b[Ee]\d{3}\b` to match staff IDs (E or e followed by exactly 3 digits)
- [x] Use `re.findall()` to extract all staff IDs from the message text
- [x] Convert asker_id and each found ID to uppercase for case-insensitive comparison
- [x] If any found ID differs from asker_id, return `{"title": "Access denied", "reason": "You can only view your own expense claims and data."}`
- [x] Otherwise return `None`

## Step 2: Test guard in isolation
- [x] Run `uv run pytest tests/test_module3b.py::test_the_guard_refuses_another_employees_id -v`
- [x] Run `uv run pytest tests/test_module3b.py::test_the_guard_lets_through_no_id_or_the_askers_own -v`
- [x] Run `uv run pytest tests/test_module3b.py::test_a_refused_message_makes_no_ai_call_and_no_tool_call -v`
- [x] Verify all three guard tests pass

## Step 3: Define agent state TypedDict
- [x] Import `TypedDict` from `typing`
- [x] Import `Content` from `google.genai.types`
- [x] Define `AgentState` TypedDict with fields:
  - `conversation: list[Content]` - the message history
  - `reply: str` - the final answer text
  - `steps: list[dict]` - chronological list of what happened
  - `ai_calls: int` - count of AI calls made
  - `input_tokens: int`, `output_tokens: int`, `total_tokens: int` - summed token usage
  - `tool_results: list[dict]` - list of {"name": str, "data": any} for each tool call
  - `session: ClientSession` - the MCP session
  - `asker_id: str` - who is asking
  - `tools: list[dict]` - the available MCP tools

## Step 4: Implement model_step function
- [x] Define `def model_step(state: AgentState) -> AgentState:`
- [x] Call `await model_tools.call_model(state["conversation"], state["tools"])`
- [x] Append the returned `content` to `state["conversation"]`
- [x] Increment `state["ai_calls"]` by 1
- [x] Add token counts to running totals (input_tokens, output_tokens, total_tokens)
- [x] Append `model_tools.ai_step(state["ai_calls"], result)` to `state["steps"]`
- [x] If `result["text"]` is non-empty, set `state["reply"] = result["text"]`
- [x] Store `result["tool_calls"]` in state (for the edge to check)
- [x] Return the updated state

## Step 5: Implement tool_step function
- [x] Define `def tool_step(state: AgentState) -> AgentState:`
- [x] Get the tool_calls from state (stored by model_step)
- [x] Initialize `calls_and_results = []`
- [x] For each tool call:
  - Record start time
  - Try calling `await model_tools.call_tool(state["session"], call.name, call.args, state["asker_id"])`
  - Catch exceptions and store as the result
  - Calculate elapsed time
  - Append `model_tools.tool_step(call.name, result, seconds)` to `state["steps"]`
  - Append `{"name": call.name, "data": result}` to `state["tool_results"]`
  - Append `(call, result)` to `calls_and_results`
- [x] Append `model_tools.tool_reply(calls_and_results)` to `state["conversation"]`
- [x] Return the updated state

## Step 6: Implement routing edge logic
- [x] Define `def should_continue(state: AgentState) -> str:`
- [x] Check if `state["ai_calls"] >= MAX_AI_CALLS` - if so, return "end"
- [x] Check if the last model result had tool_calls - retrieve from state
- [x] If tool_calls exist and not empty, return "tools"
- [x] Otherwise return "end"

## Step 7: Build and compile the LangGraph
- [x] Import `StateGraph, END` from `langgraph.graph`
- [x] Create initial state dict with conversation starting as `[types.Content(role="user", parts=[types.Part(text=text)])]`
- [x] Initialize all counters to 0 and lists to empty
- [x] Call `await model_tools.list_tools(session)` and store in initial state
- [x] Create `workflow = StateGraph(AgentState)`
- [x] Add nodes: `workflow.add_node("model", model_step)` and `workflow.add_node("tools", tool_step)`
- [x] Set entry point: `workflow.set_entry_point("model")`
- [x] Add conditional edge: `workflow.add_conditional_edges("model", should_continue, {"tools": "tools", "end": END})`
- [x] Add edge: `workflow.add_edge("tools", "model")`
- [x] Compile: `app = workflow.compile()`

## Step 8: Invoke graph and return result
- [x] Call `final_state = await app.ainvoke(initial_state)`
- [x] Return dict with:
  - `reply: final_state["reply"]`
  - `steps: final_state["steps"]`
  - `ai_calls: final_state["ai_calls"]`
  - `input_tokens, output_tokens, total_tokens: final_state[...]`
  - `tool_results: final_state["tool_results"]`

## Step 9: Run all tests
- [x] Run `uv run pytest tests/test_module3b.py -v`
- [x] Verify all tests pass
- [x] Fix any issues and re-run

## Step 10: Run end-to-end success criteria commands
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify FIN-001 is cited
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` and verify only EXP-0033 is mentioned
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` and verify refusal with no AI or tool steps
- [x] Run `uv run check.py` and verify all checks pass
