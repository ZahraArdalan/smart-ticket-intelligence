
from backend.agent_service import run_ticket_agent


subject = "Cannot access company email"

description = (
    "I cannot log in to my company email. "
    "The system says my password is incorrect."
)

print("\n========== AGENT TEST ==========\n")

response = run_ticket_agent(
    subject,
    description
)

print("\n========== FINAL AGENT RESPONSE ==========\n")

print(response)
