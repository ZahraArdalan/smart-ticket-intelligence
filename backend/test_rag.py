
from backend.rag_service import build_vector_store


print("Building the knowledge base...")

result = build_vector_store()

print("\nKnowledge base created successfully!")

print("Documents loaded:", result["documents"])
print("Chunks created:", result["chunks"])


# Test semantic search
vector_store = result["vector_store"]

question = "I cannot log in to my company email."

print("\nSearching for:", question)

results = vector_store.similarity_search(
    question,
    k=3
)

print("\nRetrieved results:")

for index, document in enumerate(results, start=1):

    print(f"\n--- Result {index} ---")
    print("Source:", document.metadata.get("source"))
    print("Content:")
    print(document.page_content)
