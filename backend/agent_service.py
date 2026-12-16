
import json
import os

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
from langgraph.graph import START, END, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from backend.ai_service import predict_ticket
from backend.rag_service import search_knowledge_base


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
    """Predict the ticket category and priority using ML models."""

    prediction = predict_ticket(subject, description)

    return json.dumps(prediction, ensure_ascii=False)


# 3. Define RAG knowledge retrieval tool

@tool
def search_knowledge_base_tool(question: str) -> str:
    """Search the IT knowledge base for relevant troubleshooting guides."""

    results = search_knowledge_base(question, k=3)

    if not results:
        return "No relevant information was found in the IT knowledge base."

    retrieved_information = []

    for index, document in enumerate(results, start=1):

        source = document.metadata.get("source", "Unknown")

        retrieved_information.append(
            f"""
Result {index}
Source: {source}
Content:
{document.page_content}
"""
        )

    return "\n\n".join(retrieved_information)


# 4. Register tools

tools = [
    predict_ticket_tool,
    search_knowledge_base_tool
]

llm_with_tools = llm.bind_tools(tools)


# 5. Define Agent node

def agent_node(state: MessagesState):

    response = llm_with_tools.invoke(state["messages"])

    return {"messages": [response]}


# 6. Build LangGraph workflow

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


# 7. Compile Agent

ticket_agent = builder.compile()


# 8. Public function to run the Agent

def run_ticket_agent(subject: str, description: str):

    messages = [
        (
            "system",
            """
You are an intelligent IT support ticket agent.

You have access to two tools:

1. predict_ticket_tool:
   Predicts the ticket category and priority using ML models.

2. search_knowledge_base_tool:
   Searches the IT knowledge base for relevant troubleshooting guides.

Instructions:

- Always use predict_ticket_tool to analyze the ticket.
- Always use search_knowledge_base_tool to retrieve relevant IT guidance.
- Report the predicted category and priority accurately.
- Do not invent reasons for the predicted priority.
- Base troubleshooting instructions only on retrieved knowledge base content.
- Do not add steps, requirements, or procedures that are not supported
  by the retrieved documents.
- If information is missing, clearly say that the knowledge base
  does not specify it.
- Mention the source document when presenting troubleshooting guidance.
- If no relevant information is found, clearly state that.
- Never claim to have reset passwords, changed settings, escalated tickets,
  or performed other actions unless a tool actually performed them.
- Use clear, practical, professional language.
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
