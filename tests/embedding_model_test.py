import ollama

response = ollama.embed(
    model="qwen3-embedding:0.6b",
    input="People should avoid flooded roads."
)

print("Embedding dimensions:", len(response["embeddings"][0]))