
from pathlib import Path
import json
import shutil

import cv2
import numpy as np
import pymupdf
import pytesseract

from langchain_core.documents import Document
from langchain_community.document_loaders import (
    PyPDFLoader,
    TextLoader
)

# This first version will:------------------------------------------------------
# - Load all PDFs and TXT files.
# - Extract PDF text page by page.
# - Use OpenCV + Tesseract when a PDF page has insufficient extractable text.
# - Attach source and page metadata.
# - Check extraction quality.
# - Save inspectable Markdown files and a JSON report.
# --------------------------------------------------------------------------------
# --------------------------------
# 1. PROJECT PATHS
# --------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent

RAW_DIR = PROJECT_ROOT / "data" / "raw"
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

MIN_TEXT_CHARS = 80


# --------------------------------
# 2. TESSERACT CONFIGURATION
# --------------------------------

tesseract_path = shutil.which("tesseract")

if not tesseract_path:
    windows_path = Path(
        r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    )

    if windows_path.exists():
        tesseract_path = str(windows_path)

if tesseract_path:
    pytesseract.pytesseract.tesseract_cmd = tesseract_path


# --------------------------------
# 3. OCR FALLBACK
# --------------------------------

def extract_ocr_text(pdf_path, page_number):

    pdf = pymupdf.open(pdf_path)

    try:
        page = pdf[page_number - 1]

        pix = page.get_pixmap(dpi=300, alpha=False)

        image = np.frombuffer(
            pix.samples,
            dtype=np.uint8
        ).reshape(pix.height, pix.width, pix.n)

        # OpenCV preprocessing
        gray = cv2.cvtColor(
            image,
            cv2.COLOR_RGB2GRAY
        )

        processed = cv2.adaptiveThreshold(
            gray,
            255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY,
            31,
            11
        )

        # OCR
        text = pytesseract.image_to_string(
            processed,
            config="--oem 3 --psm 6"
        )

        return text.strip()

    finally:
        pdf.close()


# --------------------------------
# 4. PDF LOADING
# --------------------------------

def load_pdf(file_path):

    loader = PyPDFLoader(str(file_path))
    extracted_pages = loader.load()

    documents = []

    for index, page_doc in enumerate(extracted_pages):

        page_number = index + 1
        text = page_doc.page_content.strip()

        extraction_method = "PyPDFLoader"
        quality_flags = []

        # OCR fallback for empty or low-text pages
        if len(text) < MIN_TEXT_CHARS:

            quality_flags.append("LOW_TEXT")
            
            try:
                ocr_text = extract_ocr_text(
                    file_path,
                    page_number
                )

                if len(ocr_text) > len(text):
                    text = ocr_text
                    extraction_method = "Tesseract OCR"
                    quality_flags.append("OCR_USED")

            except Exception as error:
                quality_flags.append(
                    f"OCR_FAILED: {error}"
                )

        if not text:
            quality_flags.append("EMPTY_TEXT")

        if len(text) < MIN_TEXT_CHARS:
            quality_flags.append("REVIEW_REQUIRED")

        metadata = {
            "source": str(file_path.relative_to(PROJECT_ROOT)),
            "file_name": file_path.name,
            "file_type": "pdf",
            "page_number": page_number,
            "extraction_method": extraction_method,
            "quality_flags": quality_flags
        }

        documents.append(
            Document(
                page_content=text,
                metadata=metadata
            )
        )

    return documents


# --------------------------------
# 5. TXT LOADING
# --------------------------------

def load_txt(file_path):

    loader = TextLoader(
        str(file_path),
        encoding="utf-8"
    )

    loaded_docs = loader.load()

    documents = []

    for doc in loaded_docs:

        text = doc.page_content.strip()

        flags = []

        if not text:
            flags.append("EMPTY_TEXT")

        metadata = {
            "source": str(file_path.relative_to(PROJECT_ROOT)),
            "file_name": file_path.name,
            "file_type": "txt",
            "page_number": None,
            "extraction_method": "TextLoader",
            "quality_flags": flags
        }

        documents.append(
            Document(
                page_content=text,
                metadata=metadata
            )
        )

    return documents


# --------------------------------
# 6. SAVE INSPECTABLE DOCUMENTS
# --------------------------------

def save_inspection_file(file_name, documents):

    output_file = OUTPUT_DIR / f"{Path(file_name).stem}.md"

    sections = []

    for doc in documents:

        metadata = json.dumps(
            doc.metadata,
            indent=2,
            ensure_ascii=False
        )

        sections.append(
            f"## Page {doc.metadata['page_number'] or 1}\n\n"
            f"**Metadata:**\n```json\n{metadata}\n```\n\n"
            f"**Extracted text:**\n\n{doc.page_content}\n"
        )

    output_file.write_text(
        "\n---\n\n".join(sections),
        encoding="utf-8"
    )

    return output_file


# --------------------------------
# 7. MAIN INGESTION PIPELINE
# --------------------------------

def run_ingestion():

    all_documents = []
    report = []

    files = sorted(
        file for file in RAW_DIR.iterdir()
        if file.is_file()
        and file.suffix.lower() in [".pdf", ".txt"]
    )

    if not files:
        raise FileNotFoundError(
            f"No PDF or TXT files found in {RAW_DIR}"
        )

    for file_path in files:

        print(f"\nProcessing: {file_path.name}")

        try:
            if file_path.suffix.lower() == ".pdf":
                documents = load_pdf(file_path)

            else:
                documents = load_txt(file_path)

            output_file = save_inspection_file(
                file_path.name,
                documents
            )

            all_documents.extend(documents)

            total_chars = sum(
                len(doc.page_content)
                for doc in documents
            )

            file_report = {
                "file_name": file_path.name,
                "documents_loaded": len(documents),
                "total_characters": total_chars,
                "inspection_file": str(
                    output_file.relative_to(PROJECT_ROOT)
                ),
                "pages": [
                    {
                        "page_number": doc.metadata["page_number"],
                        "characters": len(doc.page_content),
                        "method": doc.metadata["extraction_method"],
                        "quality_flags": doc.metadata["quality_flags"]
                    }
                    for doc in documents
                ],
                "status": "SUCCESS"
            }

            print(f"Loaded: {len(documents)} documents")
            print(f"Characters: {total_chars}")
            print(f"Saved: {output_file}")

        except Exception as error:

            file_report = {
                "file_name": file_path.name,
                "status": "FAILED",
                "error": str(error)
            }

            print(f"ERROR: {error}")

        report.append(file_report)

    # Save ingestion report
    report_path = OUTPUT_DIR / "ingestion_report.json"

    report_path.write_text(
        json.dumps(report, indent=4, ensure_ascii=False),
        encoding="utf-8"
    )

    print("\n================================")
    print("INGESTION COMPLETED")
    print("================================")
    print(f"Files found: {len(files)}")
    print(f"Documents loaded: {len(all_documents)}")
    print(f"Report: {report_path}")


if __name__ == "__main__":
    run_ingestion()
