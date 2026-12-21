
from pathlib import Path
import pymupdf

PDF_PATH = Path(
    "data/raw/imd_heavy_rain_services_6pages.pdf"
)

OUTPUT_DIR = Path(
    "data/inspection/diagram_review"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

pdf = pymupdf.open(PDF_PATH)

# PDF page numbers are 1-indexed for humans
pages_to_extract = [2, 6]

for page_number in pages_to_extract:

    page = pdf[page_number - 1]

    pix = page.get_pixmap(
        dpi=300,
        alpha=False
    )

    output_path = (
        OUTPUT_DIR / f"page_{page_number}_diagram.png"
    )

    pix.save(str(output_path))

    print(f"Saved: {output_path}")

pdf.close()

print("\nDiagram page extraction completed.")
