"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

import model_tools

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """The state that flows through the agent graph."""
    conversation: list[types.Content]
    reply: str
    steps: list[dict]
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list[dict]
    session: ClientSession
    asker_id: str
    tools: list[dict]
    last_tool_calls: list  # Store tool calls from model for the routing edge


async def model_step(state: AgentState) -> AgentState:
    """Call the model with the current conversation and tools."""
    result = await model_tools.call_model(state["conversation"], state["tools"])
    
    # Append the model's response to the conversation
    state["conversation"].append(result["content"])
    
    # Increment AI call counter
    state["ai_calls"] += 1
    
    # Add token counts
    state["input_tokens"] += result["usage_metadata"]["input_tokens"]
    state["output_tokens"] += result["usage_metadata"]["output_tokens"]
    state["total_tokens"] += result["usage_metadata"]["total_tokens"]
    
    # Record this AI step
    state["steps"].append(model_tools.ai_step(state["ai_calls"], result))
    
    # If the model gave us text (not just tool calls), save it as the reply
    if result["text"]:
        state["reply"] = result["text"]
    
    # Store tool calls for the routing edge to check
    state["last_tool_calls"] = result["tool_calls"]
    
    return state


async def tool_step(state: AgentState) -> AgentState:
    """Call each tool the model requested and add results to the conversation."""
    tool_calls = state["last_tool_calls"]
    calls_and_results = []
    
    for call in tool_calls:
        start = time.time()
        try:
            result = await model_tools.call_tool(
                state["session"],
                call.name,
                call.args,
                state["asker_id"]
            )
        except Exception as e:
            result = e
        
        seconds = round(time.time() - start, 2)
        
        # Record this tool step
        state["steps"].append(model_tools.tool_step(call.name, result, seconds))
        
        # Save the tool result
        state["tool_results"].append({"name": call.name, "data": result})
        
        # Collect for the tool reply message
        calls_and_results.append((call, result))
    
    # Append the tool results to the conversation for the model to see
    state["conversation"].append(model_tools.tool_reply(calls_and_results))
    
    return state


def should_continue(state: AgentState) -> str:
    """Decide whether to continue calling tools or end."""
    # Stop if we've reached the AI call limit
    if state["ai_calls"] >= MAX_AI_CALLS:
        return "end"
    
    # Continue to tools if the model requested any
    if state["last_tool_calls"]:
        return "tools"
    
    # Otherwise we're done
    return "end"


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Get the available tools
    tools = await model_tools.list_tools(session)
    
    # Initialize the state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "reply": "",
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "session": session,
        "asker_id": asker_id,
        "tools": tools,
        "last_tool_calls": [],
    }
    
    # Build the graph
    workflow = StateGraph(AgentState)
    
    # Add the two nodes
    workflow.add_node("model", model_step)
    workflow.add_node("tools", tool_step)
    
    # Set the entry point
    workflow.set_entry_point("model")
    
    # Add conditional edge from model: go to tools or end
    workflow.add_conditional_edges(
        "model",
        should_continue,
        {
            "tools": "tools",
            "end": END,
        }
    )
    
    # After tools, always go back to model
    workflow.add_edge("tools", "model")
    
    # Compile and run
    app = workflow.compile()
    final_state = await app.ainvoke(initial_state)
    
    # Return the result in the expected format
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
