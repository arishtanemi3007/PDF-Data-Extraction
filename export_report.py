import os
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
# Integrated the dynamic router and core token cleaners from our engine
from reconcile_engine import get_xbrl_data, discover_matching_company_files, dynamic_semantic_page_router, clean_and_extract_numeric_tokens, normalize_text_key
import pdfplumber

def build_pdf_flat_pool_dynamically(pdf_path, page_routing_map):
    """Recreates our location-agnostic PDF parsing logic for the presentation exporter."""
    borderless_table_settings = {
        "vertical_strategy": "text",
        "horizontal_strategy": "text",
        "intersection_tolerance": 5,
        "snap_y_tolerance": 3,
    }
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
                        # Drop "p1_" prefixes to maintain layout-agnostic matching
                        pdf_flat_pool[norm_key] = {
                            "DCYMain": numeric_tokens[-2],
                            "DPYMain": numeric_tokens[-1]
                        }
    return pdf_flat_pool

def generate_excel_report(company_token, xml_path, pdf_path, output_excel_path):
    print(f"🚀 Processing side-by-side presentation matrix for: [{company_token}]")
    
    # 1. Map document layouts and parse data streams dynamically
    page_routing_map = dynamic_semantic_page_router(pdf_path)
    xbrl_dataset = get_xbrl_data(xml_path)
    pdf_dataset = build_pdf_flat_pool_dynamically(pdf_path, page_routing_map)
    
    # Restored your exact location-agnostic presentation map
    reconciliation_map = {
        # --- Question 1: Energy ---
        "TotalElectricityConsumptionFromRenewableSources": {"cat": "Energy", "pdf_key": "totalelectricityconsumptiona"},
        "TotalFuelConsumptionFromRenewableSources": {"cat": "Energy", "pdf_key": "totalfuelconsumptionb"},
        "TotalEnergyConsumedFromRenewableSources": {"cat": "Energy", "pdf_key": "totalenergyconsumptionabc"},
        "TotalElectricityConsumptionFromNonRenewableSources": {"cat": "Energy", "pdf_key": "totalelectricityconsumptiond"},
        "TotalFuelConsumptionFromNonRenewableSources": {"cat": "Energy", "pdf_key": "totalfuelconsumptione"},
        
        # --- Question 3: Water Withdrawal ---
        "WaterWithdrawalBySurfaceWater": {"cat": "Water", "pdf_key": "isurfacewaterd"},
        "WaterWithdrawalByGroundwater": {"cat": "Water", "pdf_key": "iigroundwaterst"},
        "WaterWithdrawalByThirdPartyWater": {"cat": "Water", "pdf_key": "iiithirdpartywaterna"},
        "TotalVolumeOfWaterWithdrawal": {"cat": "Water", "pdf_key": "totalvolumeofwaterwithdrawaliiiiiiivvor"},
        "TotalVolumeOfWaterConsumption": {"cat": "Water", "pdf_key": "totalvolumeofwaterconsumptioninkilolitres"},
        
        # --- Question 6: Air Emissions Other Than GHG ---
        "TotalNoxEmissions": {"cat": "Air Emissions", "pdf_key": "noxkg"},
        "TotalSoxEmissions": {"cat": "Air Emissions", "pdf_key": "soxkg"},
        "TotalParticulateMatterEmissions": {"cat": "Air Emissions", "pdf_key": "particulatematterpmkg"},
        
        # --- Question 7: GHG Emissions ---
        "TotalScope1Emissions": {"cat": "GHG Emissions", "pdf_key": "chnohfcspfcssfo"},
        "TotalScope2Emissions": {"cat": "GHG Emissions", "pdf_key": "ghgintocochnohfcspfcssfa"},
        
        # --- Question 8: Waste Management ---
        "PlasticWaste": {"cat": "Waste", "pdf_key": "ualplasticwastea"},
        "EWaste": {"cat": "Waste", "pdf_key": "epewasteb"},
        "BioMedicalWaste": {"cat": "Waste", "pdf_key": "biomedicalwastec"},
        "ConstructionAndDemolitionWaste": {"cat": "Waste", "pdf_key": "constructionanddemolitionwasted"},
        "BatteryWaste": {"cat": "Waste", "pdf_key": "batterywastee"},
        "TotalWasteGenerated": {"cat": "Waste", "pdf_key": "totalabcdefgh"}
    }

    side_by_side_rows = []
    
    # Process the metrics back into your pristine side-by-side layout format
    for xbrl_tag, meta in reconciliation_map.items():
        category = meta["cat"]
        pdf_key = meta["pdf_key"]
        
        # Pull XBRL values safely from parsed categories
        xbrl_cy = 0.0
        xbrl_py = 0.0
        for cat_key in xbrl_dataset.keys():
            if xbrl_tag in xbrl_dataset[cat_key].get("DCYMain", {}):
                xbrl_cy = xbrl_dataset[cat_key]["DCYMain"][xbrl_tag]["value"]
            if xbrl_tag in xbrl_dataset[cat_key].get("DPYMain", {}):
                xbrl_py = xbrl_dataset[cat_key]["DPYMain"][xbrl_tag]["value"]
        
        # Fetch PDF layout data parsed from target pages
        pdf_entry = pdf_dataset.get(pdf_key, {"DCYMain": "N/A", "DPYMain": "N/A"})
        pdf_cy = pdf_entry.get("DCYMain", "N/A")
        pdf_py = pdf_entry.get("DPYMain", "N/A")
        
        # Calculate individual variances
        var_cy = abs(xbrl_cy - pdf_cy) if isinstance(pdf_cy, (int, float)) else "N/A"
        var_py = abs(xbrl_py - pdf_py) if isinstance(pdf_py, (int, float)) else "N/A"
        
        # Determine consolidated audit status states
        status_cy = "MATCH" if (isinstance(var_cy, (int, float)) and var_cy < 0.20) else ("NOT FOUND" if pdf_cy == "N/A" else "MISMATCH")
        status_py = "MATCH" if (isinstance(var_py, (int, float)) and var_py < 0.20) else ("NOT FOUND" if pdf_py == "N/A" else "MISMATCH")
        
        overall_status = "✅ PERFECT MATCH" if (status_cy == "MATCH" and status_py == "MATCH") else "⚠️ AUDIT ALERT"
        
        side_by_side_rows.append({
            "Category": category,
            "XBRL Tag String": xbrl_tag,
            "XBRL CY": xbrl_cy,
            "PDF CY": pdf_cy,
            "Variance CY": var_cy,
            "XBRL PY": xbrl_py,
            "PDF PY": pdf_py,
            "Variance PY": var_py,
            "Audit Status": overall_status
        })

    df = pd.DataFrame(side_by_side_rows)
    
    # Initialize openpyxl workspace
    wb = Workbook()
    ws = wb.active
    ws.title = "BRSR Side-by-Side Audit"
    ws.views.sheetView[0].showGridLines = True
    
    # Advanced Corporate Palette Styles
    header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid") 
    match_fill = PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid")  
    alert_fill = PatternFill(start_color="FFF2CC", end_color="FFF2CC", fill_type="solid")  
    
    white_bold = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    regular_font = Font(name="Calibri", size=11, bold=False)
    bold_font = Font(name="Calibri", size=11, bold=True)
    
    thin_line = Side(border_style="thin", color="D9D9D9")
    thick_bottom = Side(border_style="medium", color="000000")
    cell_border = Border(left=thin_line, right=thin_line, top=thin_line, bottom=thin_line)
    
    headers = list(df.columns)
    ws.append(headers)
    
    for col_num, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col_num)
        cell.fill = header_fill
        cell.font = white_bold
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = Border(left=thin_line, right=thin_line, top=thin_line, bottom=thick_bottom)
        
    for row_idx, row_data in enumerate(df.values, start=2):
        ws.append(list(row_data))
        status_val = row_data[-1]
        
        row_fill = match_fill if "PERFECT" in status_val else alert_fill
        
        for col_idx in range(1, len(headers) + 1):
            cell = ws.cell(row=row_idx, column=col_idx)
            cell.font = regular_font
            cell.border = cell_border
            cell.fill = row_fill
            
            if col_idx in [3, 4, 5, 6, 7, 8]:
                cell.alignment = Alignment(horizontal="right", vertical="center")
                if isinstance(cell.value, (int, float)):
                    if cell.value < 0.0001 and cell.value > 0:
                        cell.number_format = '0.000000000'
                    else:
                        cell.number_format = '#,##0.00'
            elif col_idx == 9:
                cell.alignment = Alignment(horizontal="center", vertical="center")
                cell.font = bold_font
            else:
                cell.alignment = Alignment(horizontal="left", vertical="center")
                
    # Sheet 2: Diagnostic Dump Layer
    ws_debug = wb.create_sheet(title="PDF Extracted Key Dump")
    ws_debug.views.sheetView[0].showGridLines = True
    ws_debug.append(["Extracted Dictionary Key", "CY Flat Float", "PY Flat Float"])
    for k, v in pdf_dataset.items():
        ws_debug.append([k, v["DCYMain"], v["DPYMain"]])
        
    for sheet in wb.worksheets:
        for col in sheet.columns:
            max_len = max(len(str(cell.value or '')) for cell in col)
            col_letter = get_column_letter(col[0].column)
            sheet.column_dimensions[col_letter].width = max(max_len + 3, 12)
            
    wb.save(output_excel_path)
    print(f"🎉 Executive Report successfully saved to: {output_excel_path}")

if __name__ == "__main__":
    company_queue = discover_matching_company_files()
    output_dir = "Data/output_reports"
    
    if not company_queue:
        print("⚠️ No matching profiles available to compile reports.")
    else:
        print(f"🔄 Presenter Layer running batch export across {len(company_queue)} companies...")
        for token, paths in company_queue.items():
            report_name = f"{token}_BRSR_Verification_Report3.xlsx"
            report_path = os.path.join(output_dir, report_name)
            generate_excel_report(token, paths["xbrl"], paths["pdf"], report_path)