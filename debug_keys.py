import pdfplumber
import re

def normalize_text_key(text_string):
    cleaned = re.sub(r'^\d+\s*', '', text_string.strip())
    return re.sub(r'[^a-zA-Z]', '', cleaned).lower()

with pdfplumber.open("Data/isolated_pdf/infy_principle6.pdf") as pdf:
    for idx, page in enumerate(pdf.pages):
        tables = page.extract_tables(table_settings={
            "vertical_strategy": "text",
            "horizontal_strategy": "text",
            "intersection_tolerance": 5,
            "snap_y_tolerance": 3,
        })
        if not tables: continue
        print(f"\n--- 🔍 RAW PARSED KEYS FOR PHYSICAL PAGE {idx + 1} ---")
        for row in tables[0]:
            cells = [str(c).strip() for c in row if c is not None and str(c).strip() != ""]
            if len(cells) >= 3:
                label = " ".join(cells[:-2])
                print(f"Original Text: '{label}' ➡️ Normalized Key: '{normalize_text_key(label)}'")