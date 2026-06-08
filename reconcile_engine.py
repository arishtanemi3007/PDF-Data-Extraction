import os
import json
import re
import pdfplumber
from lxml import etree
from brsr_mapping_dict import BRSR_TAXONOMY_MAP, clean_extracted_data

def get_xbrl_data(xml_path):
    """Parses raw XBRL XML directly to feed our validation engine."""
    parser = etree.XMLParser(recover=True, remove_blank_text=True)
    tree = etree.parse(xml_path, parser)
    root = tree.getroot()
    
    raw_records = []
    # Broadened tracking keywords to ensure all 5 pillars are fully captured from XBRL
    keywords = [
        "energy", "electricity", "fuel", "waste", "plastic", 
        "withdrawal", "consumption", "nox", "sox", "particulate", 
        "scope", "ghg", "emission"
    ]
    
    for element in root.iter():
        local_name = etree.QName(element).localname
        if any(kw in local_name.lower() for kw in keywords):
            val = element.text.strip() if element.text else "EMPTY"
            if val != "EMPTY" and len(val) < 60:
                raw_records.append({
                    "tag": local_name,
                    "value": val,
                    "fy_ref": element.get("contextRef", "N/A"),
                    "unit": element.get("unitRef", "N/A")
                })
    return clean_extracted_data(raw_records)

def normalize_text_key(text_string):
    """Cleans structural text strings down to pure lowercase alphabetic characters."""
    cleaned = re.sub(r'^\d+\s*', '', text_string.strip())
    return re.sub(r'[^a-zA-Z]', '', cleaned).lower()

def clean_and_extract_numeric_tokens(row_cells):
    """
    Scans an unaligned row matrix, isolates clean numeric tokens by stripping 
    attached layout footnotes, and separates them from text label segments.
    """
    text_fragments = []
    numeric_values = []
    
    for cell in row_cells:
        cell_str = str(cell).strip()
        if not cell_str:
            continue
            
        # Clean standard inline commas and layout symbols
        cleaned_token = cell_str.replace(",", "")
        
        # Strip trailing footnote masks like (1), (2), (a), (11)
        cleaned_token = re.sub(r'\(\d+\)$|\([a-zA-Z]\)$', '', cleaned_token)
        
        # Guardrail: Check if token contains at least one actual number digit
        if re.match(r'^[0-9.]+$', cleaned_token) and any(char.isdigit() for char in cleaned_token):
            try:
                numeric_values.append(float(cleaned_token))
            except ValueError:
                text_fragments.append(cell_str)
        elif cleaned_token.lower() == 'nil':
            numeric_values.append(0.0)
        else:
            text_fragments.append(cell_str)
            
    return " ".join(text_fragments), numeric_values

def discover_matching_company_files():
    """Scans the incoming workspace and automatically matches files based on company prefix identifiers."""
    xbrl_dir = "Data/incoming_xbrl"
    pdf_dir = "Data/incoming_pdfs"
    
    matched_pairs = {}
    
    if not os.path.exists(xbrl_dir) or not os.path.exists(pdf_dir):
        return matched_pairs
        
    for xbrl_file in os.listdir(xbrl_dir):
        if xbrl_file.lower().endswith('.xml'):
            company_token = os.path.splitext(xbrl_file)[0].upper()
            xbrl_path = os.path.join(xbrl_dir, xbrl_file)
            
            pdf_path = None
            for pdf_file in os.listdir(pdf_dir):
                if pdf_file.upper().startswith(company_token) and pdf_file.lower().endswith('.pdf'):
                    pdf_path = os.path.join(pdf_dir, pdf_file)
                    break
                    
            if pdf_path:
                matched_pairs[company_token] = {
                    "xbrl": xbrl_path,
                    "pdf": pdf_path
                }
    return matched_pairs

def dynamic_semantic_page_router(pdf_path):
    """Scans the PDF to map physical pages where core SEBI statutory questions begin."""
    print("\n🔍 Activating Front-End Semantic Router...")
    anchors = {
        "Energy": "details of total energy consumption",
        "Water": "water withdrawal by source",
        "Air Emissions": "please provide details of air emissions",
        "GHG Emissions": "provide details of greenhouse gas emissions",
        "Waste": "details of total waste generated"
    }
    category_page_map = {cat: None for cat in anchors}
    
    with pdfplumber.open(pdf_path) as pdf:
        for page_idx, page in enumerate(pdf.pages):
            text = page.extract_text()
            if not text:
                continue
            text_lc = text.lower()
            for category, anchor_phrase in anchors.items():
                if category_page_map[category] is None and anchor_phrase in text_lc:
                    category_page_map[category] = page_idx
                    print(f"📍 Found [{category}] anchor on physical PDF Page {page_idx + 1}")
                    
    fallbacks = {"Energy": 0, "Water": 1, "Air Emissions": 2, "GHG Emissions": 3, "Waste": 4}
    for category, page in category_page_map.items():
        if page is None:
            category_page_map[category] = fallbacks[category]
            print(f"⚠️ Anchor missing for [{category}]. Using fallback coordinate Page {fallbacks[category] + 1}")
            
    return category_page_map

def run_single_company_audit(company_token, xbrl_path, pdf_path):
    """Executes the verification matrix using location-agnostic token mapping."""
    print(f"\n======================================================================================")
    print(f"🤖 RUNNING REGULATORY AUDIT CORE FOR COMPANY: [{company_token}]")
    print(f"======================================================================================")
    
    page_routing_map = dynamic_semantic_page_router(pdf_path)
    xbrl_dataset = get_xbrl_data(xbrl_path)
    
    borderless_table_settings = {
        "vertical_strategy": "text",
        "horizontal_strategy": "text",
        "intersection_tolerance": 5,
        "snap_y_tolerance": 3,
    }
    
    # NEW: Location-agnostic global dictionary pool (no hardcoded "p1_" prefixes)
    pdf_flat_pool = {}
    
    with pdfplumber.open(pdf_path) as pdf:
        for category, target_page_idx in page_routing_map.items():
            if target_page_idx >= len(pdf.pages):
                continue
                
            page = pdf.pages[target_page_idx]
            tables = page.extract_tables(table_settings=borderless_table_settings)
            if not tables:
                continue
            
            for table in tables:
                for row in table:
                    row_cells = [c for c in row if c is not None and str(c).strip() != ""]
                    if len(row_cells) < 2:
                        continue
                        
                    label_text, numeric_tokens = clean_and_extract_numeric_tokens(row_cells)
                    
                    if len(numeric_tokens) >= 2:
                        norm_key = normalize_text_key(label_text)
                        # We use the pure normalized row text as the absolute identifier
                        pdf_flat_pool[norm_key] = {
                            "DCYMain": numeric_tokens[-2],
                            "DPYMain": numeric_tokens[-1]
                        }
    
    # Updated mapping dictionary using purely layout-flexible text keys
    # Updated to perfectly align with the underlying XBRL taxonomy tags
    reconciliation_map = {
        "TotalElectricityConsumptionFromRenewableSources": "totalelectricityconsumptiona",
        "TotalFuelConsumptionFromRenewableSources": "totalfuelconsumptionb",
        "TotalEnergyConsumedFromRenewableSources": "totalenergyconsumptionabc",
        "TotalElectricityConsumptionFromNonRenewableSources": "totalelectricityconsumptiond",
        "TotalFuelConsumptionFromNonRenewableSources": "totalfuelconsumptione",
        "WaterWithdrawalBySurfaceWater": "isurfacewaterd",
        "WaterWithdrawalByGroundwater": "iigroundwaterst",
        "WaterWithdrawalByThirdPartyWater": "iiithirdpartywaterna",
        "TotalVolumeOfWaterWithdrawal": "totalvolumeofwaterwithdrawaliiiiiiivvor",
        "TotalVolumeOfWaterConsumption": "totalvolumeofwaterconsumptioninkilolitres",
        
        # FIXED: Removed 'Total' prefix to capture the active XBRL streams
        "NoxEmissions": "noxkg",
        "SoxEmissions": "soxkg",
        "ParticulateMatterEmissions": "particulatematterpmkg",
        
        "TotalScope1Emissions": "chnohfcspfcssfo",
        "TotalScope2Emissions": "ghgintocochnohfcspfcssfa",
        "PlasticWaste": "ualplasticwastea",
        "EWaste": "epewasteb",
        "BioMedicalWaste": "biomedicalwastec",
        "ConstructionAndDemolitionWaste": "constructionanddemolitionwasted",
        "BatteryWaste": "batterywastee",
        "TotalWasteGenerated": "totalabcdefgh"
    }
    
    print(f"\n{'XBRL REGULATORY METRIC':<52} | {'YEAR':<8} | {'STATUS':<12}")
    print("======================================================================================")
    
    # Global fallback scan across categories to catch parsed XBRL data blocks safely
    for category_key in xbrl_dataset.keys():
        for fy in ["DCYMain", "DPYMain"]:
            for xbrl_tag, xbrl_meta in xbrl_dataset[category_key].get(fy, {}).items():
                if xbrl_tag in reconciliation_map:
                    pdf_key = reconciliation_map[xbrl_tag]
                    xbrl_val = xbrl_meta["value"]
                    pdf_val = pdf_flat_pool.get(pdf_key, {}).get(fy, None)
                    year_label = "2024-25" if fy == "DCYMain" else "2023-24"
                    
                    if pdf_val is not None:
                        variance = abs(xbrl_val - pdf_val)
                        status = "✅ MATCH" if variance < 0.20 else f"❌ MISMATCH (XBRL: {xbrl_val} | PDF: {pdf_val})"
                    else:
                        status = "⚠️ NOT FOUND"
                        
                    print(f"{xbrl_tag:<52} | {year_label:<8} | {status:<12}")

if __name__ == "__main__":
    company_queue = discover_matching_company_files()
    if not company_queue:
        print("⚠️ No matching XBRL and PDF company profiles found in target incoming directories.")
    else:
        print(f"💼 Batch Scanner active. Discovered {len(company_queue)} target profiles: {list(company_queue.keys())}")
        for token, paths in company_queue.items():
            run_single_company_audit(token, paths["xbrl"], paths["pdf"])