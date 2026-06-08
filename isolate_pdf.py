import os
import fitz  # PyMuPDF

def isolate_principle_6(input_pdf_path, output_pdf_path, start_page, end_page):
    """
    Slices a heavy PDF down to just the target BRSR Principle 6 pages.
    Uses physical page numbers (the numbers shown by your browser/reader header).
    """
    if not os.path.exists(input_pdf_path):
        print(f"❌ Error: Source PDF not found at '{input_pdf_path}'")
        print("Please check if the file is named exactly INFY.pdf and sits in Data/isolated_pdfs/")
        return

    print(f"📂 Opening source report: {input_pdf_path}")
    doc = fitz.open(input_pdf_path)
    total_pages = len(doc)
    
    # Validation guardrails for page ranges
    if start_page < 1 or end_page > total_pages or start_page > end_page:
        print(f"❌ Error: Invalid page range {start_page}-{end_page}. Total physical pages: {total_pages}")
        doc.close()
        return

    # PyMuPDF uses 0-indexed pages programmatically.
    # If Edge says page 161, it's actually index 160 in Python.
    start_idx = start_page - 1
    end_idx = end_page - 1  # insert_pdf 'to_page' is inclusive
    
    print(f"✂ Slicing physical pages {start_page} to {end_page} (Indices: {start_idx} to {end_idx})...")
    
    try:
        new_doc = fitz.open()
        # Extract the range cleanly
        new_doc.insert_pdf(doc, from_page=start_idx, to_page=end_idx)
        
        # Ensure destination directory exists
        os.makedirs(os.path.dirname(output_pdf_path), exist_ok=True)
        
        new_doc.save(output_pdf_path)
        new_doc.close()
        print(f"🎉 Success! Isolated segment saved to: {output_pdf_path}")
    except Exception as e:
        print(f"❌ Slicing failed: {e}")
    finally:
        doc.close()

if __name__ == "__main__":
    # Standardized paths based on your locked-in directory layout
    heavy_file = "Data/isolated_pdf/INFY.pdf"
    target_file = "Data/isolated_pdf/infy_principle6.pdf"
    
    # TO DO: Check Edge for the physical end page of Principle 6.
    # Assuming an approximate 15-page framework for now. Replace 175 with your exact end page!
    edge_start_page = 161
    edge_end_page = 169
    
    isolate_principle_6(heavy_file, target_file, start_page=edge_start_page, end_page=edge_end_page)