import os
from lxml import etree  # pyright: ignore[reportMissingImports]

def inspect_xbrl_tags(file_path):
    """
    Parses raw XBRL XML to spot how target environmental elements are tagged.
    """
    if not os.path.exists(file_path):
        print(f"❌ Error: File not found at {file_path}")
        print("Please check the filename and ensure it's in the right directory.")
        return

    # Parse the XML file safely
    parser = etree.XMLParser(recover=True, remove_blank_text=True)
    try:
        tree = etree.parse(file_path, parser)
        root = tree.getroot()
    except Exception as e:
        print(f"❌ XML Parsing Error: {e}")
        return
    
    print("\n" + "="*50)
    print("--- 1. NAMESPACES IDENTIFIED IN THIS FILING ---")
    print("="*50)
    for prefix, uri in root.nsmap.items():
        if prefix: # Ignore default None prefix for clean printing
            print(f"Prefix: {prefix:<10} -> URI: {uri}")
    print("-" * 50)

    print("\n" + "="*50)
    print("--- 2. SCANNING FOR TARGET ENVIRONMENTAL TAGS ---")
    print("="*50)
    # Target keywords to match what we need from the 12 Essential indicators
    keywords = ["energy", "electricity", "water", "withdrawal", "emission", "waste", "ghg", "consumption"]
    
    match_count = 0
    # Iterate through all elements in the XML tree
    for element in root.iter():
        # Clean the local name from the namespace bracket prefix: {http://...}tagName
        local_name = etree.QName(element).localname
        
        # Check if any of our core keywords match the tag name (case-insensitive)
        if any(kw in local_name.lower() for kw in keywords):
            context_ref = element.get("contextRef", "N/A")
            unit_ref = element.get("unitRef", "N/A")
            val = element.text.strip() if element.text else "EMPTY"
            
            # Print matching data points, avoiding massive blocks of descriptive text for now
            if val != "EMPTY" and len(val) < 60:  
                print(f"Tag: {local_name:<35} | Value: {val:<12} | FY_Ref: {context_ref:<12} | Unit: {unit_ref}")
                match_count += 1

    if match_count == 0:
        print("⚠ No matching environmental tags found. Try opening the XML file in text editor to check raw tags.")

if __name__ == "__main__":
    # Look inside your Data/raw_xbrl folder and replace this with your actual filename
    # e.g., "Data/raw_xbrl/infy_2025.xml" or whatever your downloaded file is named
    sample_xbrl = "Data/raw_xbrl/INFY.xml" 
    
    inspect_xbrl_tags(sample_xbrl)