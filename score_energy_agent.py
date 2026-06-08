import json
import os
from reconcile_engine import discover_matching_company_files, dynamic_semantic_page_router, clean_and_extract_numeric_tokens, normalize_text_key
import pdfplumber

def get_deterministic_code_baseline():
    """Pulls the 100% verified programmatic ground truth for the Energy section."""
    pdf_source = "Data/incoming_pdfs/infy_principle6.pdf"
    routing_map = dynamic_semantic_page_router(pdf_source)
    target_page_idx = routing_map.get("Energy")
    
    borderless_table_settings = {
        "vertical_strategy": "text",
        "horizontal_strategy": "text",
        "intersection_tolerance": 5,
        "snap_y_tolerance": 3,
    }
    
    code_baseline_pool = {}
    with pdfplumber.open(pdf_source) as pdf:
        page = pdf.pages[target_page_idx]
        tables = page.extract_tables(table_settings=borderless_table_settings)
        for table in tables:
            for row in table:
                row_cells = [c for c in row if c is not None and str(c).strip() != ""]
                if len(row_cells) < 2:
                    continue
                label_text, numeric_tokens = clean_and_extract_numeric_tokens(row_cells)
                if len(numeric_tokens) >= 2:
                    norm_key = normalize_text_key(label_text)
                    code_baseline_pool[norm_key] = {
                        "DCYMain": numeric_tokens[-2],
                        "DPYMain": numeric_tokens[-1]
                    }
    return code_baseline_pool

def run_quality_scorecard():
    print("\n📊 Initializing Multi-Agent Quality Scorecard Matrix...")
    
    # 1. Fetch Ground Truth (Code Baseline) & AI Output
    ground_truth = get_deterministic_code_baseline()
    agent_json_path = "Data/output_reports/agent_energy_output.json"
    
    if not os.path.exists(agent_json_path):
        print(f"❌ Sub-agent JSON artifact missing at {agent_json_path}. Run run_energy_agent.py first.")
        return
        
    with open(agent_json_path, "r") as f:
        agent_data = json.load(f)
        
    # 2. Render Corporate Confusion Matrix
    print("\n" + "="*95)
    print(f"{'ENERGY METRIC KEY STRINGS':<35} | {'FY':<7} | {'CODE BASELINE':<15} | {'AI SUB-AGENT':<12} | {'VARIANCE STATUS'}")
    print("="*95)
    
    perfect_matches = 0
    total_fields = 0
    
    for metric_key in agent_data.keys():
        for fy in ["DCYMain", "DPYMain"]:
            total_fields += 1
            fy_label = "2024-25" if fy == "DCYMain" else "2023-24"
            
            # Fetch values safely
            true_val = ground_truth.get(metric_key, {}).get(fy, "N/A")
            ai_val = agent_data.get(metric_key, {}).get(fy, "N/A")
            
            # --- Format normalization to bridge the 0.0 vs None / null gap ---
            norm_true = 0.0 if true_val in ["N/A", None, "None", 0.0, 0] else float(true_val)
            norm_ai = 0.0 if ai_val in ["N/A", None, "None", "null", "Null"] else float(ai_val)
            
            # Calculate absolute precision delta using normalized floats
            calc_diff = abs(norm_true - norm_ai)
                
            if calc_diff < 0.01:
                status = "✅ 0.00 (PERFECT)"
                perfect_matches += 1
            else:
                status = f"❌ ERR Delta: {calc_diff:,}"
                
            # Keep display intuitive by retaining original strings for visual inspection
            print(f"{metric_key:<35} | {fy_label:<7} | {str(true_val):<15} | {str(ai_val):<12} | {status}")
            
    print("="*95)
    accuracy_pct = (perfect_matches / total_fields) * 100 if total_fields > 0 else 0
    print(f"📈 SUB-AGENT DATA QUALITY SCORE: {accuracy_pct:.1f}% ACCURACY")
    print("="*95)

if __name__ == "__main__":
    run_quality_scorecard()