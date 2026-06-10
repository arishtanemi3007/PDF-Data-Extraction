import os
import json
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

def run_ghg_excel_export():
    json_path = "Data/output_reports/agent_gemma_ghg_output.json"
    excel_path = "Data/output_reports/agent_gemma_ghg_output2.xlsx"
    
    if not os.path.exists(json_path):
        print(f"❌ Source JSON file missing at: {json_path}")
        return
        
    print(f"📖 Reading dynamic JSON payload from: {json_path}...")
    with open(json_path, "r") as f:
        data = json.load(f)
        
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "GHG Emissions Matrix"
    ws.views.sheetView[0].showGridLines = True

    # Styles
    header_fill = PatternFill(start_color="34495E", end_color="34495E", fill_type="solid")
    header_font = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")
    category_fill = PatternFill(start_color="F2F4F4", end_color="F2F4F4", fill_type="solid")
    category_font = Font(name="Segoe UI", size=10, bold=True, color="2C3E50")
    macro_total_font = Font(name="Segoe UI", size=10, bold=True, color="000000")
    breakup_font = Font(name="Segoe UI", size=10, italic=True, color="566573")
    regular_font = Font(name="Segoe UI", size=10, bold=False, color="000000")
    
    thin_side = Side(border_style="thin", color="BDC3C7")
    thin_border = Border(left=thin_side, right=thin_side, top=thin_side, bottom=thin_side)
    double_bottom = Border(left=thin_side, right=thin_side, top=thin_side, bottom=Side(border_style="double", color="2C3E50"))

    # Title
    ws.merge_cells("A1:F1")
    ws["A1"] = "BRSR Principle 6: Greenhouse Gas (GHG) Emissions Verification Matrix (Adaptive Mode)"
    ws["A1"].font = Font(name="Segoe UI", size=14, bold=True, color="2C3E50")
    ws["A1"].alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[1].height = 30
    ws.append([])

    # Grid Headers
    headers = ["Reporting Classification", "Disclosed Greenhouse Gas Metric", "Unit of Measurement", "Fiscal 2025 (Current Year)", "Fiscal 2024 (Previous Year)", "Manual Verification Status"]
    ws.append(headers)
    ws.row_dimensions[3].height = 24
    for col_num, h in enumerate(headers, 1):
        cell = ws.cell(row=3, column=col_num)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center" if col_num not in [1, 2] else "left", vertical="center")
        cell.border = thin_border

    ghg_data = data.get("ghg_emissions_scope_1_2", {})
    gas_labels = {"co2": "Carbon Dioxide (CO2)", "ch4": "Methane (CH4)", "n2o": "Nitrous Oxide (N2O)", "hfcs": "Hydrofluorocarbons (HFCs)", "pfcs": "Perfluorocarbons (PFCs)", "sf6": "Sulfur Hexafluoride (SF6)", "nf3": "Nitrogen Trifluoride (NF3)"}
    current_row = 4

    # 1. Scope 1 Row Outputs
    s1_block = ghg_data.get("total_scope_1_emissions", {})
    s1_total = s1_block.get("total_value", {})
    ws.append(["Scope 1 Emissions", "Total Scope 1 Emissions", s1_total.get("unit", "Metric tonnes of CO2 equivalent"), s1_total.get("DCYMain"), s1_total.get("DPYMain"), ""])
    ws.row_dimensions[current_row].height = 20
    for c in range(1, 7):
        ws.cell(row=current_row, column=c).font = macro_total_font
        ws.cell(row=current_row, column=c).border = thin_border
    ws.cell(row=current_row, column=1).fill = category_fill
    current_row += 1

    for gas_key, display_label in gas_labels.items():
        vals = s1_block.get("breakup_if_available", {}).get(gas_key, {})
        dcy = vals.get("DCYMain") if isinstance(vals, dict) else None
        dpy = vals.get("DPYMain") if isinstance(vals, dict) else None
        ws.append(["Scope 1 Emissions", f"   ↳ {display_label}", "Metric tonnes", dcy, dpy, ""])
        ws.row_dimensions[current_row].height = 20
        for c in range(1, 7):
            ws.cell(row=current_row, column=c).font = breakup_font
            ws.cell(row=current_row, column=c).border = thin_border
        ws.cell(row=current_row, column=1).fill = category_fill
        current_row += 1

    # 2. Scope 2 Row Outputs
    s2_block = ghg_data.get("total_scope_2_emissions", {})
    s2_total = s2_block.get("total_value", {})
    ws.append(["Scope 2 Emissions", "Total Scope 2 Emissions", s2_total.get("unit", "Metric tonnes of CO2 equivalent"), s2_total.get("DCYMain"), s2_total.get("DPYMain"), ""])
    ws.row_dimensions[current_row].height = 20
    for c in range(1, 7):
        ws.cell(row=current_row, column=c).font = macro_total_font
        ws.cell(row=current_row, column=c).border = thin_border
    ws.cell(row=current_row, column=1).fill = category_fill
    current_row += 1

    for gas_key, display_label in gas_labels.items():
        vals = s2_block.get("breakup_if_available", {}).get(gas_key, {})
        dcy = vals.get("DCYMain") if isinstance(vals, dict) else None
        dpy = vals.get("DPYMain") if isinstance(vals, dict) else None
        ws.append(["Scope 2 Emissions", f"   ↳ {display_label}", "Metric tonnes", dcy, dpy, ""])
        ws.row_dimensions[current_row].height = 20
        for c in range(1, 7):
            ws.cell(row=current_row, column=c).font = breakup_font
            ws.cell(row=current_row, column=c).border = thin_border
        ws.cell(row=current_row, column=1).fill = category_fill
        current_row += 1

    # 3. Standard Intensity Output
    std_intensity = ghg_data.get("standard_intensity_metrics", {}).get("total_scope_1_and_2_per_rupee_of_turnover", {})
    ws.append(["Carbon Intensity", "Total Scope 1 and Scope 2 emissions per rupee of turnover", std_intensity.get("unit"), std_intensity.get("DCYMain"), std_intensity.get("DPYMain"), ""])
    ws.row_dimensions[current_row].height = 20
    for c in range(1, 7):
        ws.cell(row=current_row, column=c).font = macro_total_font
        ws.cell(row=current_row, column=c).border = double_bottom
    ws.cell(row=current_row, column=1).fill = category_fill
    current_row += 1

    # 4. 🚀 ADAPTIVE GENERATION LOOP: Read and dynamically append any additional items caught by the reasoning block
    extra_metrics = ghg_data.get("additional_disclosed_metrics", [])
    for metric_obj in extra_metrics:
        # Prevent appending blank dummy objects
        p_name = metric_obj.get("parameter_name")
        if not p_name or "extract exact row" in p_name.lower():
            continue
            
        ws.append([
            "Carbon Intensity (Dynamic)", 
            p_name, 
            metric_obj.get("unit", "N/A"), 
            metric_obj.get("DCYMain"), 
            metric_obj.get("DPYMain"), 
            ""
        ])
        ws.row_dimensions[current_row].height = 20
        for c in range(1, 7):
            ws.cell(row=current_row, column=c).font = regular_font
            ws.cell(row=current_row, column=c).border = double_bottom
        ws.cell(row=current_row, column=1).fill = category_fill
        current_row += 1

    # Format cell data logic 
    for r in range(4, current_row):
        ws.cell(row=r, column=1).alignment = Alignment(horizontal="left", vertical="center")
        ws.cell(row=r, column=2).alignment = Alignment(horizontal="left", vertical="center")
        ws.cell(row=r, column=3).alignment = Alignment(horizontal="center", vertical="center")
        ws.cell(row=r, column=3).font = Font(name="Segoe UI", size=10, italic=True, color="7F8C8D")
        ws.cell(row=r, column=6).alignment = Alignment(horizontal="center", vertical="center")
        
        for col_num in [4, 5]:
            cell = ws.cell(row=r, column=col_num)
            cell.alignment = Alignment(horizontal="right", vertical="center")
            if cell.value is not None:
                try:
                    val_clean = float(str(cell.value).replace(",", "").strip())
                    cell.value = val_clean
                    if abs(val_clean) < 0.001 and val_clean != 0:
                        cell.number_format = '0.000000000' # Safeguard long floats
                    elif isinstance(val_clean, float) and not val_clean.is_integer():
                        cell.number_format = '0.00'
                    else:
                        cell.number_format = '#,##0'
                except ValueError:
                    cell.number_format = '@'

    # Dropdowns
    dv = DataValidation(type="list", formula1='"Verified - Match, Variance Flagged, Omitted / Legitimate"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"F4:F{current_row-1}")

    for col in ws.columns:
        max_len = 0
        col_letter = get_column_letter(col[0].column)
        for cell in col:
            if cell.row == 1: continue
            if cell.value:
                max_len = max(max_len, len(str(cell.value)))
        ws.column_dimensions[col_letter].width = max(max_len + 4, 14)

    ws.freeze_panes = "A4"
    wb.save(excel_path)
    print(f"📊 Success! Adaptive side-by-side matrix compiled at: {excel_path}")

if __name__ == "__main__":
    run_ghg_excel_export()