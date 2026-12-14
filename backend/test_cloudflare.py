
import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv()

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

response = llm.invoke(
    "Reply with exactly: Cloudflare connection successful."
)

print("\nCloudflare response:")
print(response.content)
