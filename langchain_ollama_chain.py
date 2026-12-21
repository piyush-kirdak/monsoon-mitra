"""
Day 3: First LangChain chain with a local Ollama model.

Install: python -m pip install -r requirements.txt
Check exact model tag: ollama list
Run: python langchain_ollama_chain.py
"""

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama

# Replace only if `ollama list` shows a different exact tag.
MODEL_NAME = "qwen3.5:4b"

QUESTIONS = [
    "What is a large language model? Explain in simple words.",
    "What is the difference between an AI model and an AI application?",
    "Explain Python lists with a small example.",
    "What is an API, and why do AI applications use APIs?",
    "Explain the difference between a prompt and a prompt template.",
]


def main():
    print(f"Connecting to Ollama model: {MODEL_NAME}")

    try:
        model = ChatOllama(model=MODEL_NAME, temperature=0)
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a helpful AI engineering tutor. "
                       "Answer clearly in beginner-friendly language."),
            ("human", "{question}"),
        ])
        parser = StrOutputParser()

        # LCEL pipeline: prompt -> model -> plain string
        chain = prompt | model | parser

        for number, question in enumerate(QUESTIONS, start=1):
            print("\n" + "=" * 70)
            print(f"QUESTION {number}: {question}")
            print("-" * 70)
            try:
                answer = chain.invoke({"question": question})
                print("ANSWER:")
                print(answer)
            except Exception as exc:
                print(f"Generation error: {type(exc).__name__}: {exc}")
                print("Check that Ollama is running and the model tag is installed.")

    except Exception as exc:
        print(f"Initialization error: {type(exc).__name__}: {exc}")
        print("Check package installation, Ollama service, and exact model tag.")


if __name__ == "__main__":
    main()
