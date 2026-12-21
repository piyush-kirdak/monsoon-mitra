from langchain_ollama import OllamaEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.services.ingestion import (
    RAW_DIR,
    load_pdf,
    load_txt
)


# 1. Load ingested documents
def load_documents():

    documents = []

    files = sorted(
        file for file in RAW_DIR.iterdir()
        if file.is_file()
        and file.suffix.lower() in [".pdf", ".txt"]
    )

    for file_path in files:

        if file_path.suffix.lower() == ".pdf":
            documents.extend(load_pdf(file_path))
        else:
            documents.extend(load_txt(file_path))

    return documents


# 2. Chunking experiments
def create_chunks(documents, chunk_size, chunk_overlap):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap
    )

    return splitter.split_documents(documents)

# 3. Validate chunks and embeddings
def validate_pipeline(chunks, vectors, experiment_name):

    print(f"\n========== {experiment_name} VALIDATION ==========")

    # Check chunk-vector count
    print("Total chunks:", len(chunks))
    print("Total vectors:", len(vectors))

    assert len(chunks) == len(vectors), "Chunk-vector count mismatch!"

    # Check embedding dimensions
    dimensions = {len(vector) for vector in vectors}

    print("Embedding dimensions:", dimensions)

    assert dimensions == {1024}, "Unexpected embedding dimensions!"

    # Check metadata for every chunk
    required_fields = ["source", "file_name", "file_type"]

    for index, chunk in enumerate(chunks):

        for field in required_fields:
            assert field in chunk.metadata, (
                f"Chunk {index} missing metadata: {field}"
            )

    print("Metadata validation: PASSED")
    print("Chunk-vector validation: PASSED")


# 4. Initialize embedding model
embeddings = OllamaEmbeddings(
    model="qwen3-embedding:0.6b"
)


# 5. Main pipeline
def main():

    documents = load_documents()

    print("Documents loaded:", len(documents))

    # Experiment A
    chunks_a = create_chunks(documents, 500, 50)

    # Experiment B
    chunks_b = create_chunks(documents, 1000, 150)

    print("\nExperiment A:", len(chunks_a), "chunks")
    print("Experiment B:", len(chunks_b), "chunks")

    # Generate embeddings for both experiments
    vectors_a = embeddings.embed_documents(
        [chunk.page_content for chunk in chunks_a]
    )

    vectors_b = embeddings.embed_documents(
        [chunk.page_content for chunk in chunks_b]
    )

    # Validate Experiment A
    validate_pipeline(chunks_a, vectors_a, "Experiment A")

    # Validate Experiment B
    validate_pipeline(chunks_b, vectors_b, "Experiment B")


if __name__ == "__main__":
    main()