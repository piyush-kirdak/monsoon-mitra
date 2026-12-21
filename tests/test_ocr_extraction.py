
from pathlib import Path

import pymupdf  # PyMuPDF
import pytesseract
from PIL import Image

import pytesseract

pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)


# --------------------------------
# 1. Configuration
# --------------------------------

PDF_PATH = Path(
    "data/raw/imd_heavy_rain_services_6pages.pdf"
)

OUTPUT_DIR = Path(
    "data/inspection/imd_heavy_rain_services_6pages"
)

IMAGE_DIR = OUTPUT_DIR / "page_images"

OCR_OUTPUT = OUTPUT_DIR / "ocr_extracted.txt"

# Windows Tesseract installation path.
# Change this if Tesseract is installed elsewhere.
TESSERACT_PATH = Path(
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

# Use English OCR
OCR_LANGUAGE = "eng"

# Render PDF at 300 DPI for better OCR quality
DPI = 300


# --------------------------------
# 2. Setup
# --------------------------------

def setup():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    IMAGE_DIR.mkdir(parents=True, exist_ok=True)

    if not PDF_PATH.exists():
        raise FileNotFoundError(
            f"PDF not found: {PDF_PATH}"
        )

    if TESSERACT_PATH.exists():
        pytesseract.pytesseract.tesseract_cmd = str(
            TESSERACT_PATH
        )

    # Verify Tesseract installation
    print("Tesseract version:")
    print(pytesseract.get_tesseract_version())


# --------------------------------
# 3. Extract text using OCR
# --------------------------------

def extract_pdf_text():

    pdf = pymupdf.open(PDF_PATH)

    extracted_pages = []
    total_characters = 0

    print(f"\nPDF: {PDF_PATH.name}")
    print(f"Total pages: {len(pdf)}")

    for page_number, page in enumerate(pdf, start=1):

        print("\n" + "=" * 60)
        print(f"PROCESSING PAGE {page_number}")
        print("=" * 60)

        # Render page into a high-resolution image
        pix = page.get_pixmap(
            dpi=DPI,
            alpha=False
        )

        image_path = (
            IMAGE_DIR / f"page_{page_number}.png"
        )

        pix.save(str(image_path))

        # Open rendered page image
        image = Image.open(image_path)

        # Perform OCR
        extracted_text = pytesseract.image_to_string(
            image,
            lang=OCR_LANGUAGE
        )

        extracted_text = extracted_text.strip()

        # Display extraction information
        character_count = len(extracted_text)
        total_characters += character_count

        print(f"Characters extracted: {character_count}")

        if character_count == 0:
            print("WARNING: No text extracted!")

        else:
            print("\nText preview:")
            print(extracted_text[:1000])

        # Store page-wise results
        extracted_pages.append(
            f"\n\n{'=' * 60}\n"
            f"PAGE {page_number}\n"
            f"{'=' * 60}\n\n"
            f"{extracted_text}"
        )

    pdf.close()

    # Save combined OCR output
    OCR_OUTPUT.write_text(
        "\n".join(extracted_pages),
        encoding="utf-8"
    )

    print("\n" + "=" * 60)
    print("OCR EXTRACTION COMPLETED")
    print("=" * 60)

    print(f"Total characters: {total_characters}")
    print(f"Extracted text: {OCR_OUTPUT}")
    print(f"Page images: {IMAGE_DIR}")


# --------------------------------
# 4. Main
# --------------------------------

if __name__ == "__main__":

    try:
        setup()
        extract_pdf_text()

    except Exception as error:
        print("\nERROR OCCURRED")
        print(f"{type(error).__name__}: {error}")
