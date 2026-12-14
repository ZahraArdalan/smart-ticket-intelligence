
from backend.agent_service import ticket_agent

messages = [
    (
        "system",
        """
        You are an IT support agent.
        You MUST use predict_ticket_tool to classify
        the ticket and predict its priority.
        Then explain the results and suggest solutions.
        """
    ),
    (
        "human",
        """
        Subject: Cannot access company email

        Description: I cannot log in to my company email.
        The system says my password is incorrect.
        """
    ),
]

result = ticket_agent.invoke({"messages": messages})

print("\n========== EXECUTION TRACE ==========\n")

for message in result["messages"]:
    print(f"\nMessage type: {type(message).__name__}")

    if getattr(message, "tool_calls", None):
        print("Tool calls:", message.tool_calls)

    if message.type == "tool":
        print("Tool result:", message.content)

print("\n========== FINAL AGENT RESPONSE ==========\n")
print(result["messages"][-1].content)
