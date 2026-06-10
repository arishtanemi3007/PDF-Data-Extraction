import os
import json
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

def run_air_excel_export():
    # Enforces strict alignment with your standardized output naming conventions
    json_path = "Data/output_reports/agent_gemma_air_output.json"
    excel_path = "Data/output_reports/agent_gemma_air_output.xlsx"
    
    if not os.path.exists(json_path):
        print(f"❌ Cannot export to Excel. Source JSON file missing at: {json_path}")
        print("Please ensure the Gemma air emissions agent (agent_air.py) has run successfully first.")
        return
        
    print(f"📖 Reading source JSON payload from: {json_path}...")
    with open(json_path, "r") as f:
        data = json.load(f)
        
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Air Emissions Matrix"
    
    # Force grid lines to stay visible across standard spreadsheet viewers
    ws.views.sheetView[0].showGridLines = True

    # 🎨 Slate Gray Professional Theme Configurations
    header_fill = PatternFill(start_color="34495E", end_color="34495E", fill_type="solid")
    header_font = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")
    category_fill = PatternFill(start_color="F2F4F4", end_color="F2F4F4", fill_type="solid")
    category_font = Font(name="Segoe UI", size=10, bold=True, color="2C3E50")
    regular_font = Font(name="Segoe UI", size=10, bold=False, color="000000")
    total_font = Font(name="Segoe UI", size=10, bold=True, color="000000")
    
    thin_side = Side(border_style="thin", color="BDC3C7")
    thin_border = Border(left=thin_side, right=thin_side, top=thin_side, bottom=thin_side)

    # Title Block
    ws.merge_cells("A1:F1")
    ws["A1"] = "BRSR Principle 6: Air Emissions (Non-GHG) Verification Audit Matrix"
    ws["A1"].font = Font(name="Segoe UI", size=14, bold=True, color="2C3E50")
    ws["A1"].alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[1].height = 30
    ws.append([]) # Empty spacer row

    # Headers for Side-by-Side Comparative Review with Unit Isolation
    headers = [
        "Category", 
        "Parameter / Chemical Metric", 
        "Unit Specified",
        "Fiscal 2025 (Current Year)", 
        "Fiscal 2024 (Previous Year)", 
        "Manual Verification Status"
    ]
    ws.append(headers)
    ws.row_dimensions[3].height = 24
    
    for col_num, h in enumerate(headers, 1):
        cell = ws.cell(row=3, column=col_num)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center" if col_num not in [1, 2] else "left", vertical="center")
        cell.border = thin_border

    # Human-Readable Presentation Label Mappings matching official NSE layout
    display_names = {
        "nox": "Nitrogen Oxides (NOx)",
        "sox": "Sulphur Oxides (SOx)",
        "particulate_matter_pm": "Particulate Matter (PM)",
        "persistent_organic_pollutants_pop": "Persistent Organic Pollutants (POP)",
        "volatile_organic_compounds_voc": "Volatile Organic Compounds (VOC)",
        "hazardous_air_pollutants_hap": "Hazardous Air Pollutants (HAP)",
        "others_specify": "Others (Custom Specified)"
    }

    emissions_data = data.get("air_emissions_disclosures", {})
    
    current_row = 4
    for metric_key, display_label in display_names.items():
        metric_values = emissions_data.get(metric_key, {})
        
        # Pull values out safely from nested metric blocks
        unit_val = metric_values.get("unit", "N/A")
        dcy_val = metric_values.get("DCYMain")
        dpy_val = metric_values.get("DPYMain")
        
        # Handle dynamic label modifications if the "Others" key contains a specific name
        if metric_key == "others_specify" and "label_name" in metric_values and metric_values["label_name"]:
            display_label = f"Others – {metric_values['label_name']}"
            
        ws.append(["Air Emissions", display_label, unit_val, dcy_val, dpy_val, ""])
        ws.row_dimensions[current_row].height = 20
        
        for col_num in range(1, 7):
            cell = ws.cell(row=current_row, column=col_num)
            cell.border = thin_border
            cell.font = regular_font
            
            if col_num == 1:
                cell.fill = category_fill
                cell.font = category_font
                cell.alignment = Alignment(horizontal="left", vertical="center")
            elif col_num == 2:
                cell.alignment = Alignment(horizontal="left", vertical="center")
            elif col_num == 3:
                cell.alignment = Alignment(horizontal="center", vertical="center")
                cell.font = Font(name="Segoe UI", size=10, italic=True, color="566573")
            elif col_num in [4, 5]:
                cell.alignment = Alignment(horizontal="right", vertical="center")
                
                # Format strings like "Nil", "NA", or convert actual numerical readings
                if cell.value is not None:
                    try:
                        val_float = float(str(cell.value).replace(",", "").strip())
                        cell.value = val_float # Convert back to a raw numerical primitive
                        
                        if abs(val_float) < 0.001 and val_float != 0:
                            cell.number_format = '0.000000000' # Deep fractional precision scales
                        elif isinstance(val_float, float) and not val_float.is_integer():
                            cell.number_format = '0.00'
                        else:
                            cell.number_format = '#,##0' # Commas for mass counts
                    except ValueError:
                        cell.number_format = '@' # Keep as safe text block if word-based (e.g. "Nil")
            elif col_num == 6:
                cell.alignment = Alignment(horizontal="center", vertical="center")
                
        current_row += 1

    # Inject Interactive Status Selection Dropdowns to column F
    dv = DataValidation(type="list", formula1='"Verified - Match, Variance Flagged, Omitted / Legitimate"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"F4:F{current_row-1}")

    # Auto-optimize column metrics width boundaries to fully prevent row truncations
    for col in ws.columns:
        max_len = 0
        col_letter = get_column_letter(col[0].column)
        for cell in col:
            if cell.row == 1: continue
            if cell.value:
                max_len = max(max_len, len(str(cell.value)))
        ws.column_dimensions[col_letter].width = max(max_len + 4, 14)

    # Pin headers on scroll operations
    ws.freeze_panes = "A4"
    
    os.makedirs(os.path.dirname(excel_path), exist_ok=True)
    wb.save(excel_path)
    print(f"📊 Success! Side-by-side Air Emissions matrix compiled at: {excel_path}")

if __name__ == "__main__":
    run_air_excel_export()