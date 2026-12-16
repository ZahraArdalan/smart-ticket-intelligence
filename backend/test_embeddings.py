
from sentence_transformers import SentenceTransformer

print("Loading embedding model...")

model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2"
)

sentences = [
    "How to reset an email password.",
    "I cannot log in to my company email.",
    "How to fix a printer connection problem."
]

embeddings = model.encode(sentences)

print("\nModel loaded successfully!")
print("Number of sentences:", len(embeddings))
print("Embedding dimensions:", embeddings.shape)

print("\nFirst embedding (first 10 values):")
print(embeddings[0][:10])
