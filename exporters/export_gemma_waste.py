import os
import json
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

def run_waste_excel_export():
    json_path = "Data/output_reports/agent_gemma_waste_output.json"
    excel_path = "Data/output_reports/agent_gemma_waste_output2.xlsx"
    
    if not os.path.exists(json_path):
        print(f"❌ Source JSON file missing at: {json_path}")
        return
        
    print(f"📖 Reading dynamic JSON payload from: {json_path}...")
    with open(json_path, "r") as f:
        data = json.load(f)
        
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Waste Audit Matrix"
    ws.views.sheetView[0].showGridLines = True

    # Styles
    header_fill = PatternFill(start_color="34495E", end_color="34495E", fill_type="solid")
    section_fill = PatternFill(start_color="2C3E50", end_color="2C3E50", fill_type="solid")
    category_fill = PatternFill(start_color="F2F4F4", end_color="F2F4F4", fill_type="solid")
    
    header_font = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")
    section_font = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")
    category_font = Font(name="Segoe UI", size=10, bold=True, color="2C3E50")
    macro_total_font = Font(name="Segoe UI", size=10, bold=True, color="000000")
    regular_font = Font(name="Segoe UI", size=10, bold=False, color="000000")
    
    thin_side = Side(border_style="thin", color="BDC3C7")
    thin_border = Border(left=thin_side, right=thin_side, top=thin_side, bottom=thin_side)
    double_bottom = Border(left=thin_side, right=thin_side, top=thin_side, bottom=Side(border_style="double", color="2C3E50"))

    # Title
    ws.merge_cells("A1:F1")
    ws["A1"] = "BRSR Principle 6: Sequential Waste Management & Intensity Audit Ledger"
    ws["A1"].font = Font(name="Segoe UI", size=14, bold=True, color="2C3E50")
    ws["A1"].alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[1].height = 30
    ws.append([])

    current_row = 3
    ledger = data.get("question_9_waste_management_ledger", {})

    def apply_row_styles(row_idx, font, border, fill=None):
        for col_num in range(1, 7):
            cell = ws.cell(row=row_idx, column=col_num)
            cell.font = font
            cell.border = border
            if fill:
                cell.fill = fill

    # 1. GENERATION & INTENSITY SECTION
    ws.merge_cells(f"A{current_row}:F{current_row}")
    ws[f"A{current_row}"] = "1. Waste Generation & Intensity Parameters"
    ws[f"A{current_row}"].fill = section_fill
    ws[f"A{current_row}"].font = section_font
    apply_row_styles(current_row, section_font, thin_border, section_fill)
    current_row += 1

    headers = ["Audit Scope", "Disclosed Row Metric", "Unit Tracker", "Fiscal 2025 (CY)", "Fiscal 2024 (PY)", "Verification Status"]
    ws.append(headers)
    apply_row_styles(current_row, header_font, thin_border, header_fill)
    current_row += 1

    gen_block = ledger.get("waste_generation_and_intensity", {})
    gen_rows = [
        ("Generation", "Plastic waste (A)", "Metric Tonnes", gen_block.get("plastic_waste_a"), regular_font, thin_border),
        ("Generation", "E-waste (B)", "Metric Tonnes", gen_block.get("e_waste_b"), regular_font, thin_border),
        ("Generation", "Biomedical waste (C)", "Metric Tonnes", gen_block.get("bio_medical_waste_c"), regular_font, thin_border),
        ("Generation", "Construction and demolition waste (D)", "Metric Tonnes", gen_block.get("construction_demolition_waste_d"), regular_font, thin_border),
        ("Generation", "Battery waste (E)", "Metric Tonnes", gen_block.get("battery_waste_e"), regular_font, thin_border),
        ("Generation", "Radioactive waste (F)", "Metric Tonnes", gen_block.get("radioactive_waste_f"), regular_font, thin_border),
        ("Generation", f"Other hazardous waste ({gen_block.get('other_hazardous_waste_g', {}).get('specification', 'used oil, etc.')}) (G)", "Metric Tonnes", gen_block.get("other_hazardous_waste_g"), regular_font, thin_border),
        ("Generation", f"Other non-hazardous waste ({gen_block.get('other_non_hazardous_waste_h', {}).get('specification', 'food waste, etc.')}) (H)", "Metric Tonnes", gen_block.get("other_non_hazardous_waste_h"), regular_font, thin_border),
        ("Macro Total", "Total (A + B + C + D + E + F + G + H)", "Metric Tonnes", gen_block.get("total_waste_generated_a_to_h"), macro_total_font, double_bottom),
        ("Intensity", "Waste intensity per rupee of turnover (Total waste / Revenue)", "Ratio", gen_block.get("waste_intensity_per_rupee_of_turnover"), regular_font, thin_border),
        ("Intensity", "Waste intensity per rupee of turnover adjusted for PPP", "Ratio", gen_block.get("waste_intensity_per_rupee_of_turnover_ppp_adjusted"), regular_font, thin_border),
        ("Intensity", "Waste intensity in terms of physical output (MT/capita)", "MT/Capita", gen_block.get("waste_intensity_in_terms_of_physical_output"), regular_font, thin_border),
        ("Intensity", "Waste intensity (optional)", "Selected Unit", gen_block.get("waste_intensity_optional"), regular_font, double_bottom),
    ]

    for scope, label, unit, values, row_font, row_border in gen_rows:
        dcy = values.get("DCYMain") if isinstance(values, dict) else values
        dpy = values.get("DPYMain") if isinstance(values, dict) else values
        ws.append([scope, label, unit, dcy, dpy, ""])
        apply_row_styles(current_row, row_font, row_border)
        ws.cell(row=current_row, column=1).fill = category_fill
        ws.cell(row=current_row, column=1).font = category_font
        current_row += 1

    current_row += 1

    # 2. RECOVERY SECTION
    ws.merge_cells(f"A{current_row}:F{current_row}")
    ws[f"A{current_row}"] = "2. Waste Recovery Operations Matrix"
    apply_row_styles(current_row, section_font, thin_border, section_fill)
    current_row += 1
    ws.append(["Audit Scope", "Disclosed Row Metric", "Unit Tracker", "Fiscal 2025 (CY)", "Fiscal 2024 (PY)", "Verification Status"])
    apply_row_styles(current_row, header_font, thin_border, header_fill)
    current_row += 1

    rec_block = ledger.get("waste_recovered_through_recycling_reuse_recovery", {})
    rec_rows = [
        ("Recovery", "(i) Recycled", "Metric Tonnes", rec_block.get("recycled_i"), regular_font, thin_border),
        ("Recovery", "(ii) Reused", "Metric Tonnes", rec_block.get("reused_ii"), regular_font, thin_border),
        ("Recovery", "(iii) Other recovery operations", "Metric Tonnes", rec_block.get("other_recovery_operations_iii"), regular_font, thin_border),
        ("Macro Total", "Total Waste Recovered Summation", "Metric Tonnes", rec_block.get("total_waste_recovered"), macro_total_font, double_bottom)
    ]
    for scope, label, unit, values, row_font, row_border in rec_rows:
        ws.append([scope, label, unit, values.get("DCYMain") if values else None, values.get("DPYMain") if values else None, ""])
        apply_row_styles(current_row, row_font, row_border)
        ws.cell(row=current_row, column=1).fill = category_fill
        ws.cell(row=current_row, column=1).font = category_font
        current_row += 1

    current_row += 1

    # 3. DISPOSAL SECTION
    ws.merge_cells(f"A{current_row}:F{current_row}")
    ws[f"A{current_row}"] = "3. Waste Disposal Operations Matrix"
    apply_row_styles(current_row, section_font, thin_border, section_fill)
    current_row += 1
    ws.append(["Audit Scope", "Disclosed Row Metric", "Unit Tracker", "Fiscal 2025 (CY)", "Fiscal 2024 (PY)", "Verification Status"])
    apply_row_styles(current_row, header_font, thin_border, header_fill)
    current_row += 1

    disp_block = ledger.get("waste_disposed_by_nature_of_disposal_method", {})
    disp_rows = [
        ("Disposal", "(i) Incineration", "Metric Tonnes", disp_block.get("incineration_i"), regular_font, thin_border),
        ("Disposal", "(ii) Landfilling", "Metric Tonnes", disp_block.get("landfilling_ii"), regular_font, thin_border),
        ("Disposal", "(iii) Other disposal operations", "Metric Tonnes", disp_block.get("other_disposal_operations_iii"), regular_font, thin_border),
        ("Macro Total", "Total Waste Disposed Summation", "Metric Tonnes", disp_block.get("total_waste_disposed"), macro_total_font, double_bottom)
    ]
    for scope, label, unit, values, row_font, row_border in disp_rows:
        ws.append([scope, label, unit, values.get("DCYMain") if values else None, values.get("DPYMain") if values else None, ""])
        apply_row_styles(current_row, row_font, row_border)
        ws.cell(row=current_row, column=1).fill = category_fill
        ws.cell(row=current_row, column=1).font = category_font
        current_row += 1

    # Format cells pass
    for r in range(4, current_row):
        if ws.cell(row=r, column=1).value is None or "parameters" in str(ws.cell(row=r, column=1).value).lower() or "matrix" in str(ws.cell(row=r, column=1).value).lower():
            continue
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
                        cell.number_format = '0.000000000000' # Accommodate the micro waste intensity ratios smoothly
                    elif isinstance(val_clean, float) and not val_clean.is_integer():
                        cell.number_format = '0.00'
                    else:
                        cell.number_format = '#,##0'
                except ValueError:
                    cell.number_format = '@'

    dv = DataValidation(type="list", formula1='"Verified - Match, Variance Flagged, Omitted / Legitimate"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"F4:F{current_row-1}")

    for col in ws.columns:
        max_len = 0
        col_letter = get_column_letter(col[0].column)
        for cell in col:
            if cell.row == 1 or cell.value is None: continue
            max_len = max(max_len, len(str(cell.value)))
        ws.column_dimensions[col_letter].width = max(max_len + 4, 14)

    wb.save(excel_path)
    print(f"📊 Success! Sequential Waste Matrix compiled at: {excel_path}")

if __name__ == "__main__":
    run_waste_excel_export()