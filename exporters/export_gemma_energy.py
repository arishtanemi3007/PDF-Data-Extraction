import os
import json
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

def run_excel_export():
    # Strict alignment with your new output naming conventions
    json_path = "Data/output_reports/agent_gemma_energy_output.json"
    excel_path = "Data/output_reports/agent_gemma_energy_output.xlsx"
    
    if not os.path.exists(json_path):
        print(f"❌ Cannot export to Excel. Source JSON file missing at: {json_path}")
        print("Please ensure the Gemma energy agent has run successfully first.")
        return
        
    print(f"📖 Reading source JSON payload from: {json_path}...")
    with open(json_path, "r") as f:
        data = json.load(f)
        
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Energy Audit Matrix"
    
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
    double_bottom = Border(left=thin_side, right=thin_side, top=thin_side, bottom=Side(border_style="double", color="2C3E50"))

    # Title Block
    ws.merge_cells("A1:E1")
    ws["A1"] = "BRSR Principle 6: Energy Consumption Verification Audit Matrix"
    ws["A1"].font = Font(name="Segoe UI", size=14, bold=True, color="2C3E50")
    ws["A1"].alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[1].height = 30
    ws.append([]) # Empty spacer row

    # Headers for Side-by-Side Comparative Review
    headers = [
        "Category", 
        "Parameter / Disclosed Metric", 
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
        cell.alignment = Alignment(horizontal="center" if col_num != 2 else "left", vertical="center")
        cell.border = thin_border

    # Human-Readable Presentation Label Mappings
    display_names = {
        "total_electricity_consumption_a": "Total Electricity Consumption (A)",
        "total_fuel_consumption_b": "Total Fuel Consumption (B)",
        "energy_consumption_through_other_sources_c": "Energy Consumption through Other Sources (C)",
        "total_energy_consumption_renewable_abc": "Total Energy Consumption (A + B + C)",
        "total_electricity_consumption_d": "Total Electricity Consumption (D)",
        "total_fuel_consumption_e": "Total Fuel Consumption (E)",
        "energy_consumption_through_other_sources_f": "Energy Consumption through Other Sources (F)",
        "total_energy_consumed_non_renewable_def": "Total Energy Consumed from Non-Renewable Sources (D + E + F)",
        "total_energy_consumed_overall": "Total Energy Consumed (A + B + C + D + E + F)",
        "energy_intensity_per_rupee_of_turnover": "Energy Intensity per Rupee of Turnover",
        "energy_intensity_per_rupee_of_turnover_adjusted_for_ppp": "Energy Intensity Adjusted for PPP",
        "energy_intensity_in_terms_of_physical_output": "Energy Intensity in terms of Physical Output (GJ/Capita)"
    }

    # Sequence Mapping to preserve organizational layout flow
    sections = [
        ("Renewable Sources", "from_renewable_sources"),
        ("Non-Renewable Sources", "from_non_renewable_sources"),
        ("Aggregated Totals", "aggregated_totals"),
        ("Energy Intensity Metrics", "energy_intensity_metrics")
    ]
    
    current_row = 4
    for section_label, json_key in sections:
        section_data = data.get(json_key, {})
        for metric, values in section_data.items():
            display_metric = display_names.get(metric, metric)
            
            # Map current and previous values side-by-side cleanly
            dcy_val = values.get("DCYMain")
            dpy_val = values.get("DPYMain")
            
            ws.append([section_label, display_metric, dcy_val, dpy_val, ""])
            ws.row_dimensions[current_row].height = 20
            
            is_total_or_intensity = "Total" in display_metric or section_label == "Energy Intensity Metrics"
            
            for col_num in range(1, 6):
                cell = ws.cell(row=current_row, column=col_num)
                cell.border = double_bottom if is_total_or_intensity else thin_border
                cell.font = total_font if is_total_or_intensity else regular_font
                
                if col_num == 1:
                    cell.fill = category_fill
                    cell.font = category_font
                    cell.alignment = Alignment(horizontal="left", vertical="center")
                elif col_num == 2:
                    cell.alignment = Alignment(horizontal="left", vertical="center")
                elif col_num in [3, 4]:
                    cell.alignment = Alignment(horizontal="right", vertical="center")
                    # Apply specific numeric formatting configurations to neutralize scientific notation strings
                    if cell.value is not None:
                        try:
                            val_float = float(str(cell.value).replace(",", "").strip())
                            cell.value = val_float # Recast to numeric float for native excel arithmetic calculations
                            if abs(val_float) < 0.001 and val_float != 0:
                                cell.number_format = '0.000000000' # Maintain long fractional scopes
                            elif isinstance(val_float, float) and not val_float.is_integer():
                                cell.number_format = '0.00'
                            else:
                                cell.number_format = '#,##0'
                        except ValueError:
                            cell.number_format = '@' # Fallback to generic text expression if conversion throws
                elif col_num == 5:
                    cell.alignment = Alignment(horizontal="center", vertical="center")
            current_row += 1

    # Inject Interactive Status Selection Dropdowns to column E
    dv = DataValidation(type="list", formula1='"Verified - Match, Variance Flagged, Omitted / Legitimate"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"E4:E{current_row-1}")

    # Set column tracking width bounds to completely avoid trailing text truncation flags
    for col in ws.columns:
        max_len = 0
        col_letter = get_column_letter(col[0].column)
        for cell in col:
            if cell.row == 1: continue
            if cell.value:
                max_len = max(max_len, len(str(cell.value)))
        ws.column_dimensions[col_letter].width = max(max_len + 4, 14)

    # Pin header boundaries on vertical navigation scrolls
    ws.freeze_panes = "A4"
    
    os.makedirs(os.path.dirname(excel_path), exist_ok=True)
    wb.save(excel_path)
    print(f"📊 Success! Side-by-side matrix compiled at: {excel_path}")

if __name__ == "__main__":
    run_excel_export()