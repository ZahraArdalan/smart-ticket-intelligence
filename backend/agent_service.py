
import json
import os

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
from langgraph.graph import START, END, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from backend.ai_service import predict_ticket


load_dotenv()


# 1. Configure Cloudflare LLM
account_id = os.getenv("CLOUDFLARE_ACCOUNT_ID")
api_token = os.getenv("CLOUDFLARE_API_TOKEN")

if not account_id or not api_token:
    raise RuntimeError("Cloudflare credentials not found in .env")


llm = ChatOpenAI(
    model="@cf/google/gemma-4-26b-a4b-it",
    api_key=api_token,
    base_url=(
        f"https://api.cloudflare.com/client/v4/"
        f"accounts/{account_id}/ai/v1"
    ),
    temperature=0.2,
)


# 2. Define ML prediction tool
@tool
def predict_ticket_tool(subject: str, description: str) -> str:
    """Predict the category and priority of a support ticket using ML models."""

    prediction = predict_ticket(subject, description)

    return json.dumps(prediction, ensure_ascii=False)


tools = [predict_ticket_tool]

llm_with_tools = llm.bind_tools(tools)


# 3. Define Agent node
def agent_node(state: MessagesState):
    response = llm_with_tools.invoke(state["messages"])

    return {"messages": [response]}


# 4. Build LangGraph workflow
builder = StateGraph(MessagesState)

builder.add_node("agent", agent_node)
builder.add_node("tools", ToolNode(tools))

builder.add_edge(START, "agent")

builder.add_conditional_edges(
    "agent",
    tools_condition,
    {
        "tools": "tools",
        END: END,
    }
)

builder.add_edge("tools", "agent")


# 5. Compile Agent
ticket_agent = builder.compile()


# 6. Public function to run the Agent
def run_ticket_agent(subject: str, description: str):

    messages = [
        (
            "system",
            """
            You are an intelligent IT support ticket agent.

            Analyze the user's support ticket.
            Use predict_ticket_tool to get the ML category
            and priority prediction.

            Explain the predicted category and priority.
            Suggest practical troubleshooting steps.
            Do not claim that you performed actions
            that you did not actually perform.
            """
        ),
        (
            "human",
            f"""
            Ticket subject: {subject}

            Ticket description: {description}
            """
        ),
    ]

    result = ticket_agent.invoke({"messages": messages})

    return result["messages"][-1].content
