"""
LangChain & LangGraph Stateful Agent Example
Generated for OpenCode integration
"""

import sys
from typing import Annotated, Sequence, TypedDict
import operator

from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langchain_core.tools import tool
from langgraph.graph import StateGraph, END, START
from langgraph.prebuilt import ToolNode
from langgraph.checkpoint.memory import MemorySaver


# 1. Define Agent State Schema
class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]


# 2. Define Custom Tools
@tool
def calculate_math(expression: str) -> str:
    """Evaluates a basic mathematical expression safely."""
    try:
        # Safe math evaluation for standard arithmetic
        allowed = set("0123456789+-*/(). ")
        if not all(c in allowed for c in expression):
            return "Error: Invalid characters in math expression"
        return str(eval(expression))
    except Exception as e:
        return f"Error: {str(e)}"


@tool
def get_system_status() -> str:
    """Returns the current system operational status."""
    return "All systems operational. LangGraph state machine active."


tools = [calculate_math, get_system_status]
tools_by_name = {t.name: t for t in tools}


# 3. Simulated Agent Node (demonstrating state transitions without requiring external API keys)
def agent_node(state: AgentState):
    messages = state["messages"]
    last_msg = messages[-1]
    
    # Process user prompt logic
    if isinstance(last_msg, HumanMessage):
        content = last_msg.content.lower()
        if "calculate" in content or "*" in content or "+" in content or "/" in content or "-" in content:
            # Extract expression
            expr = "".join([c for c in content if c in "0123456789+-*/(). "]).strip()
            if not expr:
                expr = "25 * 4"
            # Return AI message with simulated tool call
            ai_msg = AIMessage(
                content="",
                tool_calls=[{"name": "calculate_math", "args": {"expression": expr}, "id": "call_1"}]
            )
            return {"messages": [ai_msg]}
        elif "status" in content:
            ai_msg = AIMessage(
                content="",
                tool_calls=[{"name": "get_system_status", "args": {}, "id": "call_2"}]
            )
            return {"messages": [ai_msg]}
        else:
            return {"messages": [AIMessage(content="Hello! I am a LangChain & LangGraph stateful agent running in OpenCode.")]}
            
    return {"messages": [AIMessage(content="Task completed.")]}


# 4. Routing Decision Logic
def should_continue(state: AgentState) -> str:
    messages = state["messages"]
    last_message = messages[-1]
    if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
        return "tools"
    return END


# 5. Build LangGraph Workflow
workflow = StateGraph(AgentState)
workflow.add_node("agent", agent_node)
workflow.add_node("tools", ToolNode(tools))

workflow.add_edge(START, "agent")
workflow.add_conditional_edges("agent", should_continue, ["tools", END])
workflow.add_edge("tools", "agent")

# 6. Compile with Checkpointer
memory = MemorySaver()
app = workflow.compile(checkpointer=memory)


def main():
    print("=== Testing LangChain & LangGraph Stateful Agent ===")
    config = {"configurable": {"thread_id": "opencode-demo-session"}}
    
    prompts = [
        "Calculate 125 * 8",
        "What is the system status?"
    ]
    
    for prompt in prompts:
        print(f"\nUser: {prompt}")
        inputs = {"messages": [HumanMessage(content=prompt)]}
        for event in app.stream(inputs, config):
            for node, output in event.items():
                print(f"[{node.upper()}] Output:")
                for msg in output.get("messages", []):
                    if hasattr(msg, 'content') and msg.content:
                        print(f"  Content: {msg.content}")
                    if hasattr(msg, 'tool_calls') and msg.tool_calls:
                        print(f"  Tool Call: {msg.tool_calls}")

if __name__ == "__main__":
    main()
