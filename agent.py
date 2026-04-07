import os
from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from openai import OpenAI
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage, ToolMessage
from tools import (
    search_programs,
    search_admission_methods,
    search_admission_requirements,
    search_tuition_scholarships,
    calculate_score,
    suggest_admission_strategy,
)
from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.getenv("BASE_URL", "https://mkp-api.fptcloud.com")
API_KEY = os.getenv("FPT_API_KEY", "your-api-key")
client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

# 1. Đọc System Prompt
with open("system_prompt.txt", "r", encoding="utf-8") as f:
    SYSTEM_PROMPT = f.read()

# 2. Khai báo State
class AgentState(TypedDict):
    messages: Annotated[list, add_messages]

# 3. Khởi tạo LLM và Tools
tools_list = [
    search_programs,
    calculate_score,
    suggest_admission_strategy,
    search_admission_methods,
    search_admission_requirements,
    search_tuition_scholarships,
]

# Convert tools to OpenAI format
tools = []
for tool in tools_list:
    tools.append({
        "type": "function",
        "function": {
            "name": tool.name,
            "description": tool.description,
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The search query or information needed"
                    }
                },
                "required": ["query"]
            }
        }
    })

# 4. Deterministic routing helper for common admissions queries
def route_query_to_tool(query: str) -> str | None:
    normalized = query.lower()

    if any(term in normalized for term in ["học phí", "học bổng", "chi phí", "tài chính"]):
        return search_tuition_scholarships.invoke({"query": query})

    if any(term in normalized for term in ["hồ sơ", "điều kiện", "timeline", "thời gian", "deadline", "thời hạn", "nộp hồ sơ"]):
        return search_admission_requirements.invoke({"query": query})

    if any(term in normalized for term in ["phương thức", "xét tuyển", "thpt", "học bạ", "đgnl", "đgtd"]):
        return search_admission_methods.invoke({"query": query})

    if any(term in normalized for term in ["công nghệ thông tin", "cntt", "ngành cntt"]):
        if any(term in normalized for term in ["22", "khối a00", "a00", "điểm"]):
            program_info = search_programs.invoke({"query": query})
            score_info = calculate_score.invoke({"query": query})
            strategy_info = suggest_admission_strategy.invoke({"query": query})
            return f"{program_info}\n\n{score_info}\n\n{strategy_info}"
        return search_programs.invoke({"query": query})

    if any(term in normalized for term in ["tìm giúp", "tư vấn", "thông tin về ngành", "ngành cụ thể", "mã ngành", "ngành" + " "]):
        if "ngành nào" in normalized or "chưa biết ngành" in normalized:
            return None
        return search_programs.invoke({"query": query})

    return None

# 5. Agent Node
def agent_node(state: AgentState):
    messages = state["messages"]
    last_human = next((message for message in reversed(messages) if isinstance(message, HumanMessage)), None)
    if last_human:
        routed = route_query_to_tool(last_human.content)
        if routed is not None:
            return {"messages": [AIMessage(content=routed)]}

    message_payload = [{"role": "system", "content": SYSTEM_PROMPT}]

    for message in messages:
        if isinstance(message, HumanMessage):
            message_payload.append({"role": "user", "content": message.content})
        elif isinstance(message, AIMessage):
            message_payload.append({"role": "assistant", "content": message.content})
        elif isinstance(message, ToolMessage):
            message_payload.append({"role": "tool", "content": message.content, "tool_call_id": message.tool_call_id})

    response = client.chat.completions.create(
        model="gpt-oss-20b",
        messages=message_payload,
        tools=tools,
        tool_choice="auto"
    )
    response_message = response.choices[0].message

    # Check if the model wants to call a tool
    if response_message.tool_calls:
        # Return tool calls to be executed
        tool_calls = []
        for tool_call in response_message.tool_calls:
            tool_calls.append({
                "name": tool_call.function.name,
                "args": eval(tool_call.function.arguments),  # Safe since we control the tools
                "id": tool_call.id
            })
        return {"messages": [AIMessage(content=response_message.content or "", tool_calls=tool_calls)]}
    else:
        print("Trả lời trực tiếp")
        return {"messages": [AIMessage(content=response_message.content)]}

# 5. Xây dựng Graph
builder = StateGraph(AgentState)
builder.add_node("agent", agent_node)
tool_node = ToolNode(tools_list)
builder.add_node("tools", tool_node)

builder.add_edge(START, "agent")
builder.add_conditional_edges("agent", tools_condition)
builder.add_edge("tools", "agent")

graph = builder.compile()

# 6. Chat loop
if __name__ == "__main__":
    print("=" * 60)
    print("AdmissionsBuddy - Trợ lý Tuyển sinh Thông minh")
    print("Gõ 'quit' để thoát")
    print("=" * 60)

    while True:
        user_input = input("\nBạn: ").strip()
        if user_input.lower() in ("quit", "exit", "q"):
            break

        print("\nAdmissionsBuddy đang suy nghĩ...")
        result = graph.invoke({"messages": [HumanMessage(content=user_input)]})
        final = result["messages"][-1]
        print(f"\nAdmissionsBuddy: {final.content}")
