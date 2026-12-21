"""
Day 2: Ollama local-model smoke test
Uses Python's standard library only (no LangChain and no extra packages).

Before running:
1. Start Ollama.
2. Run `ollama list` and copy the exact model tag.
3. Set MODEL below to that exact tag if it differs.
"""

import json
import time
import urllib.error
import urllib.request


OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "qwen3.5:4b"  # Replace with the exact tag shown by `ollama list`.
TIMEOUT_SECONDS = 180

PROMPTS = [
    "Explain what a Large Language Model is in simple words.",
    "If I have 3 apples and buy 5 more, how many apples do I have? Explain briefly.",
    "Write a Python function to check whether a number is prime.",
]


def generate(prompt: str) -> None:
    """Send one non-streaming generation request to the local Ollama API."""
    payload = {
        "model": MODEL,
        "prompt": prompt,
        "stream": False,
    }
    request = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    print("\n" + "=" * 70)
    print(f"MODEL: {MODEL}")
    print(f"PROMPT: {prompt}")

    start = time.perf_counter()

    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            result = json.loads(response.read().decode("utf-8"))

        elapsed = time.perf_counter() - start
        print("\nRESPONSE:")
        print(result.get("response", "(No response text returned.)"))
        print(f"\nClient-measured response time: {elapsed:.2f} seconds")

        # Ollama reports durations in nanoseconds.
        total_ns = result.get("total_duration")
        load_ns = result.get("load_duration")
        if total_ns is not None:
            print(f"Ollama total duration: {total_ns / 1_000_000_000:.2f} seconds")
        if load_ns is not None:
            print(f"Ollama model-load duration: {load_ns / 1_000_000_000:.2f} seconds")

        if "prompt_eval_count" in result:
            print(f"Prompt tokens: {result['prompt_eval_count']}")
        if "eval_count" in result:
            print(f"Generated tokens: {result['eval_count']}")

    except urllib.error.HTTPError as exc:
        details = exc.read().decode("utf-8", errors="replace")
        print(f"\nHTTP error {exc.code}: {exc.reason}")
        if details:
            print(f"Details: {details}")
        if exc.code == 404:
            print("Check the exact model tag with: ollama list")
    except urllib.error.URLError as exc:
        print(f"\nCould not connect to Ollama at {OLLAMA_URL}.")
        print("Make sure Ollama is installed and running.")
        print(f"Connection details: {exc.reason}")
    except TimeoutError:
        print(f"\nRequest timed out after {TIMEOUT_SECONDS} seconds.")
        print("The model may be loading slowly or your machine may be under memory pressure.")
    except json.JSONDecodeError:
        print("\nOllama returned a response that was not valid JSON.")
    except Exception as exc:
        print(f"\nUnexpected error: {type(exc).__name__}: {exc}")


if __name__ == "__main__":
    print("Ollama local-model smoke test")
    print(f"API endpoint: {OLLAMA_URL}")
    print(f"Model tag: {MODEL}")
    for item in PROMPTS:
        generate(item)
    print("\nSmoke test finished.")
