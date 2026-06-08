import os
import pdfplumber  # pyright: ignore[reportMissingImports]
import json
import re

def clean_pdf_row(row_list):
    # Remove empty cells and strip whitespaces
    cells = [str(c).strip() for c in row_list if c is not None and str(c).strip() != ""]
    
    if len(cells) < 3:
        return None # Not a data row we can parse
    
    # Check if the last two elements look like numeric values or placeholders (e.g., 5,82,411, 0.00001078, Nil)
    numeric_pattern = r'^[0-9,.]+$|^Nil$'
    if re.match(numeric_pattern, cells[-1]) and re.match(numeric_pattern, cells[-2]):
        cy_val = cells[-2]
        py_val = cells[-1]
        
        # Combine everything before the last two columns to form the descriptive label
        label = " ".join(cells[:-2])
        
        # Clean header noise out of labels if they contain system words
        label = re.sub(r'^(In\s+fosy\s+s|I\s+nte\s+grate\s+d|Ann\s+ual|Re\s+po\s+rt|2\s+024\s+-25)\s+', '', label)
        
        return {
            "label": label.strip(),
            "cy": cy_val,
            "py": py_val
        }
    return None

def extract_structured_pdf_data(pdf_path):
    borderless_table_settings = {
        "vertical_strategy": "text",
        "horizontal_strategy": "text",
        "intersection_tolerance": 5,
        "snap_y_tolerance": 3,
    }

    extracted_pool = {}
    
    with pdfplumber.open(pdf_path) as pdf:
        # Focusing heavily on physical page 1 for Energy data
        page = pdf.pages[0]
        tables = page.extract_tables(table_settings=borderless_table_settings)
        
        if not tables:
            print("❌ Failure: Could not extract tables.")
            return {}

        raw_table = tables[0]
        for row in raw_table:
            parsed_node = clean_pdf_row(row)
            if parsed_node:
                # Add to a clean flat dictionary mapping label -> values
                extracted_pool[parsed_node["label"]] = {
                    "DCYMain": parsed_node["cy"],
                    "DPYMain": parsed_node["py"]
                }
                
    return extracted_pool

if __name__ == "__main__":
    target_pdf = "Data/isolated_pdf/infy_principle6.pdf"
    print("⏳ Running structural text-merging matrix parser...")
    pdf_data = extract_structured_pdf_data(target_pdf)
    print(json.dumps(pdf_data, indent=2))