
from pathlib import Path
import hashlib

from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings

from src.embedding.chunking_embedding import (
    load_documents,
    create_chunks
)


# 1. Database configuration
PROJECT_ROOT = Path(__file__).resolve().parents[2]

CHROMA_DIR = PROJECT_ROOT / "data" / "chroma_db"

COLLECTION_NAME = "monsoon_mitra"


# 2. Initialize embedding model
embeddings = OllamaEmbeddings(
    model="qwen3-embedding:0.6b"
)


# 3. Load documents and create chunks
def prepare_chunks():

    documents = load_documents()

    chunks = create_chunks(
        documents,
        chunk_size=500,
        chunk_overlap=50
    )

    return chunks


# 4. Generate unique ID for each chunk
def generate_chunk_ids(chunks):

    chunk_ids = []

    for chunk in chunks:

        source = chunk.metadata.get("source", "")
        page = chunk.metadata.get("page_number", "")
        content = chunk.page_content

        unique_text = f"{source}|{page}|{content}"

        chunk_id = hashlib.sha256(
            unique_text.encode("utf-8")
        ).hexdigest()

        chunk_ids.append(chunk_id)

    return chunk_ids


# 5. Clean metadata for ChromaDB
def clean_metadata(metadata):

    cleaned = {}

    for key, value in metadata.items():

        if value is None:
            continue

        if isinstance(value, list):

            if value:
                cleaned[key] = ", ".join(map(str, value))

        else:
            cleaned[key] = value

    return cleaned


# 6. Create persistent vector store

# 6. Create persistent vector store
def create_vector_store():

    chunks = prepare_chunks()

    print("Chunks prepared:", len(chunks))

    chunk_ids = generate_chunk_ids(chunks)

    # Extract text
    texts = [chunk.page_content for chunk in chunks]

    # Generate embeddings explicitly using Ollama
    vector_embeddings = embeddings.embed_documents(texts)

    print("Ollama embedding dimensions:", len(vector_embeddings[0]))

    # Initialize ChromaDB
    vector_store = Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=str(CHROMA_DIR)
    )

    # Upsert text, vectors and metadata
    vector_store._collection.upsert(
        ids=chunk_ids,
        documents=texts,
        embeddings=vector_embeddings,
        metadatas=[
            clean_metadata(chunk.metadata)
            for chunk in chunks
        ]
    )

    print("\nDocuments stored successfully.")

    print(
        "Total records in ChromaDB:",
        vector_store._collection.count()
    )

    return vector_store



if __name__ == "__main__":
    create_vector_store()
