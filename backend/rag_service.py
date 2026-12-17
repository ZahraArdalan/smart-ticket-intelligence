
import hashlib
from pathlib import Path
from functools import lru_cache

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from sentence_transformers import SentenceTransformer


# -------------------------
# Paths and configuration
# -------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

DOCUMENTS_DIR = (
    BASE_DIR / "backend" / "knowledge_base" / "documents"
)

VECTOR_STORE_DIR = (
    BASE_DIR / "backend" / "knowledge_base" / "vector_store"
)

COLLECTION_NAME = "it_knowledge_base"

CHUNK_SIZE = 500
CHUNK_OVERLAP = 80

EMBEDDING_MODEL_NAME = (
    "sentence-transformers/all-MiniLM-L6-v2"
)

MAX_DISTANCE = 1.2


# -------------------------
# Embedding model
# -------------------------

class LocalEmbeddings:

    def __init__(self):
        self.model = SentenceTransformer(
            EMBEDDING_MODEL_NAME
        )

    def embed_documents(self, texts):

        embeddings = self.model.encode(
            texts,
            normalize_embeddings=True,
            show_progress_bar=True
        )

        return embeddings.tolist()

    def embed_query(self, text):

        embedding = self.model.encode(
            text,
            normalize_embeddings=True
        )

        return embedding.tolist()


# Load embedding model only once
@lru_cache(maxsize=1)
def get_embeddings():

    return LocalEmbeddings()


# -------------------------
# Load documents
# -------------------------

def load_documents():

    documents = []

    for file_path in sorted(DOCUMENTS_DIR.glob("*.md")):

        content = file_path.read_text(
            encoding="utf-8"
        )

        if not content.strip():
            continue

        documents.append(
            Document(
                page_content=content,
                metadata={
                    "source": file_path.name
                }
            )
        )

    return documents


# -------------------------
# Split documents
# -------------------------

def split_documents(documents):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n## ", "\n", " ", ""]
    )

    return splitter.split_documents(documents)


# -------------------------
# Generate stable chunk IDs
# -------------------------

def generate_chunk_id(document):

    source = document.metadata["source"]
    content = document.page_content

    unique_text = f"{source}:{content}"

    return hashlib.sha256(
        unique_text.encode("utf-8")
    ).hexdigest()


# -------------------------
# Get existing vector store
# -------------------------

@lru_cache(maxsize=1)
def get_vector_store():

    VECTOR_STORE_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    return Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=get_embeddings(),
        persist_directory=str(VECTOR_STORE_DIR)
    )


# -------------------------
# Build / Update vector database
# -------------------------

def build_vector_store():

    documents = load_documents()

    if not documents:
        raise ValueError(
            "No Markdown documents found in the knowledge base."
        )

    chunks = split_documents(documents)

    vector_store = get_vector_store()

    collection = vector_store._collection

    existing_data = collection.get(
        include=["metadatas"]
    )

    existing_ids = existing_data["ids"]
    existing_metadatas = existing_data["metadatas"]

    current_sources = {
        document.metadata["source"]
        for document in documents
    }

    old_ids_to_delete = [
        chunk_id
        for chunk_id, metadata in zip(
            existing_ids,
            existing_metadatas
        )
        if metadata.get("source") in current_sources
    ]

    if old_ids_to_delete:
        vector_store.delete(
            ids=old_ids_to_delete
        )

    chunk_ids = [
        generate_chunk_id(chunk)
        for chunk in chunks
    ]

    vector_store.add_documents(
        documents=chunks,
        ids=chunk_ids
    )

    return {
        "documents": len(documents),
        "chunks": len(chunks),
        "vector_store": vector_store
    }


# -------------------------
# Search knowledge base
# -------------------------

def search_knowledge_base(question, k=3):

    vector_store = get_vector_store()

    results = vector_store.similarity_search_with_score(
        question,
        k=k
    )

    relevant_documents = [
        document
        for document, distance in results
        if distance <= MAX_DISTANCE
    ]

    return relevant_documents
