import os
import json
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

def run_zld_excel_export():
    json_path = "Data/output_reports/agent_gemma_zld_output.json"
    excel_path = "Data/output_reports/agent_gemma_zld_output.xlsx"
    
    if not os.path.exists(json_path):
        print(f"❌ Cannot export to Excel. Source JSON file missing at: {json_path}")
        return
        
    with open(json_path, "r") as f:
        data = json.load(f)
        
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "ZLD Audit Matrix"
    ws.views.sheetView[0].showGridLines = True

    # Theme Configurations
    header_fill = PatternFill(start_color="2C3E50", end_color="2C3E50", fill_type="solid")
    header_font = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")
    regular_font = Font(name="Segoe UI", size=10, bold=False, color="000000")
    bold_key_font = Font(name="Segoe UI", size=10, bold=True, color="34495E")
    
    thin_side = Side(border_style="thin", color="BDC3C7")
    thin_border = Border(left=thin_side, right=thin_side, top=thin_side, bottom=thin_side)

    # Title
    ws.merge_cells("A1:C1")
    ws["A1"] = "BRSR Principle 6: Zero Liquid Discharge (ZLD) Mechanism Audit Ledger"
    ws["A1"].font = Font(name="Segoe UI", size=14, bold=True, color="2C3E50")
    ws["A1"].alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[1].height = 30
    ws.append([])

    # Table Headers
    headers = ["Audit Parameter Dimension", "Extracted Disclosure Value / Statement", "Manual Verification Status"]
    ws.append(headers)
    ws.row_dimensions[3].height = 24
    
    for col_num, h in enumerate(headers, 1):
        cell = ws.cell(row=3, column=col_num)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="left" if col_num != 3 else "center", vertical="center")
        cell.border = thin_border

    # Mapping internal dictionary rows
    audit_data = data.get("zero_liquid_discharge_audit", {})
    display_dimensions = [
        ("Mechanism Implemented?", "mechanism_implemented"),
        ("Coverage Details", "coverage_details"),
        ("Implementation Details", "implementation_details"),
        ("Raw Disclosure Verified Quote", "raw_disclosure_quote")
    ]
    
    current_row = 4
    for label, json_key in display_dimensions:
        val = audit_data.get(json_key, "N/A")
        ws.append([label, val, ""])
        
        # Format the specific row characteristics
        cell_key = ws.cell(row=current_row, column=1)
        cell_val = ws.cell(row=current_row, column=2)
        cell_stat = ws.cell(row=current_row, column=3)
        
        cell_key.font = bold_key_font
        cell_key.border = thin_border
        cell_key.alignment = Alignment(vertical="top")
        
        cell_val.font = regular_font
        cell_val.border = thin_border
        # Crucial for text blocks: allow text wrapping so strings don't shoot out sideways
        cell_val.alignment = Alignment(wrap_text=True, vertical="top", horizontal="left")
        
        cell_stat.border = thin_border
        cell_stat.alignment = Alignment(horizontal="center", vertical="top")
        
        # Dynamically calculate line heights based on the string length to give the layout breathing room
        str_len = len(str(val))
        if str_len > 80:
            ws.row_dimensions[current_row].height = max(40, int(str_len / 4))
        else:
            ws.row_dimensions[current_row].height = 24
            
        current_row += 1

    # Status dropdown validations
    dv = DataValidation(type="list", formula1='"Verified - Match, Variance Flagged, Omitted / Legitimate"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"C4:C{current_row-1}")

    # Set precise fixed column sizing for qualitative reading comfort
    ws.column_dimensions['A'].width = 30
    ws.column_dimensions['B'].width = 75
    ws.column_dimensions['C'].width = 28

    wb.save(excel_path)
    print(f"📊 Qualitative ZLD Matrix successfully formatted at: {excel_path}")

if __name__ == "__main__":
    run_zld_excel_export()