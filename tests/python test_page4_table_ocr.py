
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
    "data/inspection/page4_table_ocr"
)

TESSERACT_PATH = Path(
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

DPI = 400

pytesseract.pytesseract.tesseract_cmd = str(
    TESSERACT_PATH
)


# --------------------------------
# 2. Image preprocessing
# --------------------------------

def preprocess_image(image):

    # Convert to grayscale
    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    # Enlarge the crop for better character recognition
    enlarged = cv2.resize(
        gray,
        None,
        fx=2,
        fy=2,
        interpolation=cv2.INTER_CUBIC
    )

    # Apply Otsu thresholding
    _, processed = cv2.threshold(
        enlarged,
        0,
        255,
        cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )

    return processed


# --------------------------------
# 3. OCR a table crop
# --------------------------------

def extract_table(image, table_name):

    processed = preprocess_image(image)

    image_path = (
        OUTPUT_DIR / f"{table_name}_processed.png"
    )

    cv2.imwrite(
        str(image_path),
        processed
    )

    # PSM 6 assumes a uniform block of text
    config = "--oem 3 --psm 6"

    extracted_text = pytesseract.image_to_string(
        processed,
        lang="eng",
        config=config
    ).strip()

    print("\n" + "=" * 60)
    print(f"{table_name.upper()}")
    print("=" * 60)

    print(extracted_text)

    return extracted_text


# --------------------------------
# 4. Main extraction
# --------------------------------

def main():

    if not PDF_PATH.exists():
        raise FileNotFoundError(PDF_PATH)

    if not TESSERACT_PATH.exists():
        raise FileNotFoundError(TESSERACT_PATH)

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    pdf = pymupdf.open(PDF_PATH)

    # Page 4 = index 3
    page = pdf[3]

    pix = page.get_pixmap(
        dpi=DPI,
        alpha=False
    )

    # Convert rendered page to OpenCV image
    page_image = cv2.imdecode(
        np.frombuffer(
            pix.tobytes("png"),
            dtype=np.uint8
        ),
        cv2.IMREAD_COLOR
    )

    height, width = page_image.shape[:2]

    print(f"Page dimensions: {width} x {height}")

    # --------------------------------
    # Crop 1: Rainfall classification
    # --------------------------------

    table1 = page_image[
        int(height * 0.045):int(height * 0.315),
        int(width * 0.025):int(width * 0.98)
    ]

    # --------------------------------
    # Crop 2: Category of rain spell
    # --------------------------------

    table2 = page_image[
        int(height * 0.325):int(height * 0.545),
        int(width * 0.025):int(width * 0.98)
    ]

    text1 = extract_table(
        table1,
        "rainfall_classification"
    )

    text2 = extract_table(
        table2,
        "rain_spell_category"
    )

    # Save combined result
    output_text = (
        "RAINFALL CLASSIFICATION\n\n"
        + text1
        + "\n\nCATEGORY OF RAIN SPELL\n\n"
        + text2
    )

    output_file = (
        OUTPUT_DIR / "page4_tables_extracted.txt"
    )

    output_file.write_text(
        output_text,
        encoding="utf-8"
    )

    pdf.close()

    print("\n" + "=" * 60)
    print("TARGETED TABLE OCR COMPLETED")
    print("=" * 60)

    print(f"Saved output: {output_file}")


if __name__ == "__main__":
    main()
