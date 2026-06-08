import os
import pdfplumber  # pyright: ignore[reportMissingImports]
import json

def extract_borderless_tables(pdf_path):
    if not os.path.exists(pdf_path):
        print(f"❌ Error: File not found at '{pdf_path}'")
        return

    print(f"📂 Opening isolated PDF with explicit Layout Strategies: {pdf_path}")
    
    # Advanced table settings for borderless documents
    borderless_table_settings = {
        "vertical_strategy": "text",       # Infer columns based on vertical text alignment
        "horizontal_strategy": "text",     # Infer rows based on horizontal text lines
        "intersection_tolerance": 5,       # Flex tolerance for minor alignment shifts
        "snap_y_tolerance": 3,            # Merge text elements on the exact same row line
    }

    with pdfplumber.open(pdf_path) as pdf:
        # Let's inspect Page 1 where your Energy table sits
        page = pdf.pages[0] 
        print(f"\n--- Processing Physical Page 1 via Text-Mapping Strategy ---")
        
        # Pass our explicit settings override here
        tables = page.extract_tables(table_settings=borderless_table_settings)
        
        if not tables:
            print("⚠ Text strategy missed. Trying alternative explicit column splits...")
            # Fallback: Explicitly tell the system where columns sit based on your image
            # We can programmatically slice the page horizontally
            return None
            
        print(f"🎉 Successfully captured {len(tables)} borderless table structures!")
        for idx, table in enumerate(tables):
            print(f"\n--- Extracted Matrix (Table {idx + 1}) ---")
            for row in table:
                # Clean out trailing spaces or None markers
                cleaned_row = [str(cell).strip().replace('\n', ' ') for cell in row if cell is not None]
                # Filter out completely empty spacer rows
                if any(cleaned_row):
                    print(f"Row Matrix -> {cleaned_row}")

if __name__ == "__main__":
    target_pdf = "Data/isolated_pdf/infy_principle6.pdf"
    extract_borderless_tables(target_pdf)