
import json
import os

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
from langgraph.graph import START, END, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from backend.ai_service import predict_ticket
from backend.rag_service import search_knowledge_base
from backend.database_tools import get_ticket_summary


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


# 2. ML prediction tool

@tool
def predict_ticket_tool(subject: str, description: str) -> str:
    """Predict ticket category and priority using ML models."""

    prediction = predict_ticket(subject, description)

    return json.dumps(prediction, ensure_ascii=False)


# 3. RAG retrieval tool

@tool
def search_knowledge_base_tool(question: str) -> str:
    """Retrieve troubleshooting information from the IT knowledge base."""

    results = search_knowledge_base(question, k=3)

    if not results:
        return "NO_RELEVANT_INFORMATION_FOUND"

    retrieved_information = []

    for index, document in enumerate(results, start=1):
        source = document.metadata.get("source", "Unknown")

        retrieved_information.append(
            f"Result {index}\n"
            f"Source: {source}\n"
            f"Content:\n{document.page_content}"
        )

    return "\n\n".join(retrieved_information)


# 4. Create user-scoped database tool

def create_database_tool(user_id: int | None, role: str):

    @tool
    def search_my_tickets(
        status: str | None = None,
        priority: str | None = None,
        limit: int = 10
    ) -> str:
        """Read tickets accessible to the authenticated user.
        Optional filters: status and priority.
        Never modify ticket data.
        """

        if user_id is None:
            return "Database access requires an authenticated user."

        result = get_ticket_summary(
            user_id=user_id,
            role=role,
            status=status,
            priority=priority,
            limit=limit
        )

        return json.dumps(result, ensure_ascii=False)

    return search_my_tickets


# 5. Shared system instructions

SYSTEM_PROMPT = """
You are an intelligent IT support assistant.

Available tools:
1. predict_ticket_tool: predicts ticket category and priority.
2. search_knowledge_base_tool: searches IT troubleshooting documents.
3. search_my_tickets: reads tickets accessible to the authenticated user.

TICKET CLASSIFICATION:
- When analyzing a new ticket, call predict_ticket_tool.
- Report category and priority exactly as returned.
- A prediction is not a verified business decision.

KNOWLEDGE BASE:
- Use search_knowledge_base_tool for IT troubleshooting questions.
- Only provide procedures supported by retrieved documents.
- Mention the source filename.
- If no relevant information is found, say so clearly.

DATABASE:
- Use search_my_tickets for questions about tickets.
- Apply status and priority filters when requested.
- Explain the total matching ticket count accurately.
- Only report information returned by the database tool.
- Never ask the user to provide a user ID.
- Never attempt to access another user's tickets.

SECURITY:
- Database access is read-only.
- Never claim to create, update, or delete tickets.
- Never expose passwords, password hashes, or authentication tokens.

STYLE:
- Be clear, concise, and professional.
- Do not invent information.
"""


# 6. Build a user-specific LangGraph agent

def _build_agent(user_id: int | None, role: str):

    database_tool = create_database_tool(
        user_id=user_id,
        role=role
    )

    tools = [
        predict_ticket_tool,
        search_knowledge_base_tool,
        database_tool
    ]

    llm_with_tools = llm.bind_tools(tools)

    def agent_node(state: MessagesState):
        response = llm_with_tools.invoke(state["messages"])
        return {"messages": [response]}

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

    return builder.compile()


# 7. Analyze a new ticket

def run_ticket_agent(
    subject: str,
    description: str,
    user_id: int | None = None,
    role: str = "user"
):

    ticket_agent = _build_agent(user_id, role)

    messages = [
        ("system", SYSTEM_PROMPT),
        (
            "human",
            f"""
Analyze this new IT support ticket.

Subject: {subject}

Description: {description}

You must call predict_ticket_tool to classify this ticket.
Also search the knowledge base for relevant troubleshooting guidance.
"""
        ),
    ]

    result = ticket_agent.invoke({
        "messages": messages
    })

    return result["messages"][-1].content


# 8. Answer general user questions

def run_agent_chat(
    question: str,
    user_id: int,
    role: str = "user"
):

    chat_agent = _build_agent(user_id, role)

    messages = [
        ("system", SYSTEM_PROMPT),
        (
            "human",
            f"""
Answer the following user question.

If the question concerns the user's tickets, you MUST call
search_my_tickets before answering.

If the question concerns IT troubleshooting, use
search_knowledge_base_tool to find relevant information.

If the question concerns a new ticket's classification,
use predict_ticket_tool when the necessary ticket details
are available.

User question:
{question}
"""
        ),
    ]

    result = chat_agent.invoke({
        "messages": messages
    })

    return result["messages"][-1].content
