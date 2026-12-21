
from pathlib import Path

from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings


# 1. Database configuration
PROJECT_ROOT = Path(__file__).resolve().parents[2]

CHROMA_DIR = PROJECT_ROOT / "data" / "chroma_db"

COLLECTION_NAME = "monsoon_mitra"


# 2. Initialize embedding model
embeddings = OllamaEmbeddings(
    model="qwen3-embedding:0.6b"
)


# 3. Connect to existing ChromaDB
vector_store = Chroma(
    collection_name=COLLECTION_NAME,
    embedding_function=embeddings,
    persist_directory=str(CHROMA_DIR)
)


# 4. Retrieval function
def retrieve_documents(question, k=3):

    results = vector_store.similarity_search_with_score(
        query=question,
        k=k
    )

    print("\nQuestion:", question)
    print("\nRetrieved passages:")

    for index, (document, score) in enumerate(results, start=1):

        print(f"\n---------- Result {index} ----------")

        print("Content:")
        print(document.page_content)

        print("\nSource:", document.metadata.get("source"))
        print("Page:", document.metadata.get("page_number"))

        print("Distance:", score)

    return results


# 5. Test retriever

if __name__ == "__main__":

    test_questions = [
        # Expected answers present in the documents
        "What should people do before a flood?",
        "What precautions should pedestrians take around flooded streets?",
        "How should people protect themselves from electrical hazards during floods?",
        "What food and water precautions should people follow during floods?",
        "Why should people avoid drains and culverts during flooding?",
        "How can people protect themselves from mosquitoes and snakes after floods?",
        "When should people evacuate to safer places?",

        # Expected answers may be absent — verify against retrieved evidence
        "What exact rainfall measurement triggers school closures?",
        "What is the insurance claim procedure for flood-damaged vehicles?",
        "What is the official emergency rescue helpline number for Pune?"
    ]

    for index, question in enumerate(test_questions, start=1):

        print("\n" + "=" * 60)
        print(f"TEST QUESTION {index}")
        print("=" * 60)

        retrieve_documents(question, k=3)
