
from pathlib import Path

import pymupdf
import pytesseract
import cv2
import numpy as np


# --------------------------------
# 1. Configuration
# --------------------------------

PDF_PATH = Path(
    "data/raw/imd_heavy_rain_services_6pages.pdf"
)

OUTPUT_DIR = Path(
    "data/inspection/imd_heavy_rain_services_v2"
)

IMAGE_DIR = OUTPUT_DIR / "processed_images"

OCR_OUTPUT = OUTPUT_DIR / "ocr_extracted_v2.txt"

TESSERACT_PATH = Path(
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

DPI = 400
OCR_LANGUAGE = "eng"

# Configure Tesseract
pytesseract.pytesseract.tesseract_cmd = str(
    TESSERACT_PATH
)


# --------------------------------
# 2. Image preprocessing
# --------------------------------

def preprocess_image(image_bytes):

    # Convert bytes into OpenCV image
    image_array = np.frombuffer(
        image_bytes,
        dtype=np.uint8
    )

    image = cv2.imdecode(
        image_array,
        cv2.IMREAD_COLOR
    )

    # Convert to grayscale
    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    # Apply adaptive thresholding
    processed = cv2.adaptiveThreshold(
        gray,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        31,
        11
    )

    return processed


# --------------------------------
# 3. OCR extraction
# --------------------------------

def extract_pdf_text():

    if not PDF_PATH.exists():
        raise FileNotFoundError(PDF_PATH)

    if not TESSERACT_PATH.exists():
        raise FileNotFoundError(
            f"Tesseract not found: {TESSERACT_PATH}"
        )

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    IMAGE_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    pdf = pymupdf.open(PDF_PATH)

    extracted_pages = []
    total_characters = 0

    print(f"PDF: {PDF_PATH.name}")
    print(f"Total pages: {len(pdf)}")

    for page_number, page in enumerate(
        pdf,
        start=1
    ):

        print("\n" + "=" * 60)
        print(f"PROCESSING PAGE {page_number}")
        print("=" * 60)

        # Render page at 400 DPI
        pix = page.get_pixmap(
            dpi=DPI,
            alpha=False
        )

        # Preprocess page image
        processed_image = preprocess_image(
            pix.tobytes("png")
        )

        # Save processed image
        image_path = (
            IMAGE_DIR / f"page_{page_number}.png"
        )

        cv2.imwrite(
            str(image_path),
            processed_image
        )

        # OCR configuration
        config = "--oem 3 --psm 6"

        extracted_text = pytesseract.image_to_string(
            processed_image,
            lang=OCR_LANGUAGE,
            config=config
        ).strip()

        character_count = len(extracted_text)
        total_characters += character_count

        print(
            f"Characters extracted: {character_count}"
        )

        if not extracted_text:
            print("WARNING: No text extracted!")

        else:
            print("\nText preview:")
            print(extracted_text[:1000])

        extracted_pages.append(
            f"\n\n{'=' * 60}\n"
            f"PAGE {page_number}\n"
            f"{'=' * 60}\n\n"
            f"{extracted_text}"
        )

    pdf.close()

    OCR_OUTPUT.write_text(
        "\n".join(extracted_pages),
        encoding="utf-8"
    )

    print("\n" + "=" * 60)
    print("OCR V2 COMPLETED")
    print("=" * 60)

    print(f"Total characters: {total_characters}")
    print(f"Output: {OCR_OUTPUT}")
    print(f"Processed images: {IMAGE_DIR}")


if __name__ == "__main__":

    try:
        print(
            "Tesseract version:",
            pytesseract.get_tesseract_version()
        )

        extract_pdf_text()

    except Exception as error:
        print(
            f"\nERROR: {type(error).__name__}: {error}"
        )
