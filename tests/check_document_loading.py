
from pathlib import Path

from langchain_community.document_loaders import (
    PyPDFLoader,
    TextLoader,
)

# Project paths
RAW_DIR = Path("data/raw")
OUTPUT_DIR = Path("data/inspection")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def inspect_document(file_path: Path):
    print("\n" + "=" * 65)
    print(f"FILE: {file_path.name}")
    print("=" * 65)

    try:
        # Select the appropriate loader
        if file_path.suffix.lower() == ".pdf":
            loader = PyPDFLoader(str(file_path))

        elif file_path.suffix.lower() == ".txt":
            loader = TextLoader(
                str(file_path),
                encoding="utf-8",
                autodetect_encoding=True,
            )

        else:
            print("SKIPPED: Unsupported file format")
            return

        # Load document
        documents = loader.load()

        print(f"Status: Loaded successfully")
        print(f"Extracted pages/documents: {len(documents)}")

        all_text = []

        for index, doc in enumerate(documents, start=1):
            text = doc.page_content
            metadata = doc.metadata

            print(f"\nDocument/Page: {index}")
            print(f"Metadata: {metadata}")
            print(f"Characters extracted: {len(text)}")

            if not text.strip():
                print("WARNING: No text extracted!")

            else:
                print("Text preview:")
                print(text[:500])

            all_text.append(
                f"\n--- DOCUMENT/PAGE {index} ---\n{text}"
            )

        # Save extracted text for manual inspection
        output_file = OUTPUT_DIR / f"{file_path.stem}_extracted.txt"

        output_file.write_text(
            "\n".join(all_text),
            encoding="utf-8",
        )

        print(f"\nSaved extracted text: {output_file}")

    except Exception as error:
        print(f"FAILED: {type(error).__name__}: {error}")


def main():
    if not RAW_DIR.exists():
        print(f"Folder not found: {RAW_DIR}")
        return

    files = sorted(
        file for file in RAW_DIR.iterdir()
        if file.is_file()
        and file.suffix.lower() in {".pdf", ".txt"}
    )

    if not files:
        print("No PDF or TXT files found in data/raw/")
        return

    print(f"Found {len(files)} files.")

    for file_path in files:
        inspect_document(file_path)

    print("\n" + "=" * 65)
    print("DOCUMENT LOADER TEST COMPLETED")
    print(f"Inspect extracted text inside: {OUTPUT_DIR}")
    print("=" * 65)


if __name__ == "__main__":
    main()
