
from backend.rag_service import get_vector_store

vector_store = get_vector_store()

questions = [
    "I cannot log in to my company email because my password is incorrect.",
    "How can I fix my printer connection problem?",
    "What is the best recipe for chocolate cake?",
    "How do I train a machine learning model?"
]

for question in questions:
    print("\n" + "=" * 60)
    print("Question:", question)

    results = vector_store.similarity_search_with_score(
        question,
        k=3
    )

    for document, distance in results:
        print("\nSource:", document.metadata.get("source"))
        print("Distance:", round(distance, 4))
        print("Content:", document.page_content[:150])
