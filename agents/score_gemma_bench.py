import json
import os

# Import your proven, layout-specific programmatic baseline algorithms
try:
    from score_energy_agent import get_deterministic_energy_baseline
    from score_water_agent import get_deterministic_water_baseline
    from score_air_agent import get_deterministic_air_baseline
    from score_ghg_agent import get_deterministic_ghg_baseline
    from score_waste_agent import get_deterministic_waste_baseline
except ImportError as e:
    print(f"❌ Missing one of your core module files! Ensure all score_*.py scripts are in this directory. Error: {e}")

def sanitize_to_float(value):
    """Safely normalizes formatting commas, scientific notation, and null strings."""
    if value in ["N/A", None, "None", "null", "Null", "NIL", "-", "", "ERR"]: 
        return 0.0
    if isinstance(value, (int, float)): 
        return float(value)
    try: 
        return float(str(value).replace(",", "").strip())
    except ValueError: 
        return 0.0

def run_master_gemma_scorecard():
    bench_json_path = "Data/output_reports/gemma4_bench_output.json"
    
    if not os.path.exists(bench_json_path):
        print(f"❌ Benchmark artifact missing at {bench_json_path}. Run run_gemma_bench.py first.")
        return
        
    with open(bench_json_path, "r") as f:
        gemma_data = json.load(f)
        
    # 1. Dynamically gather the 100% pure Code-Driven Control Baselines using your proven scripts
    print("🔄 Re-aligning layout settings. Pulling programmatic ground truth...")
    ground_truth = {
        "energy": get_deterministic_energy_baseline() if 'get_deterministic_energy_baseline' in locals() else {},
        "water": get_deterministic_water_baseline() if 'get_deterministic_water_baseline' in locals() else {},
        "air_emissions": get_deterministic_air_baseline() if 'get_deterministic_air_baseline' in locals() else {},
        "ghg_carbon": get_deterministic_ghg_baseline() if 'get_deterministic_ghg_baseline' in locals() else {},
        "waste": get_deterministic_waste_baseline() if 'get_deterministic_waste_baseline' in locals() else {}
    }
    
    print("\n" + "="*115)
    print(f"🏁 MASTER CROSS-PILLAR BENCHMARK SCORECARD: MODULAR CODE BASELINE VS GEMMA 4 12B")
    print("="*115)
    print(f"{'PILLAR':<15} | {'METRIC TAXONOMY KEY':<42} | {'FY':<7} | {'CODE BASELINE':<15} | {'GEMMA 4':<12} | {'STATUS'}")
    print("="*115)
    
    perfect_matches = 0
    total_fields = 0
    
    for pillar, keys_dict in gemma_data.items():
        pillar_truth = ground_truth.get(pillar, {})
        for metric_key, values in keys_dict.items():
            for fy in ["DCYMain", "DPYMain"]:
                total_fields += 1
                fy_label = "2024-25" if fy == "DCYMain" else "2023-24"
                
                # Fetch baseline value directly from the corresponding code-parser pool
                true_val = pillar_truth.get(metric_key, {}).get(fy, "N/A")
                ai_val = values.get(fy, "N/A")
                
                norm_true = sanitize_to_float(true_val)
                norm_ai = sanitize_to_float(ai_val)
                
                # Evaluation conditions logic
                if true_val == "N/A" and ai_val in ["N/A", None, "null", "-", "ERR"]:
                    status = "✅ MATCH (OMITTED)"
                    perfect_matches += 1
                else:
                    calc_diff = abs(norm_true - norm_ai)
                    # 1e-5 tolerance captures floating-point transformations and scientific notations flawlessly
                    if calc_diff < 0.00001 and true_val != "N/A":
                        status = "✅ PERFECT MATCH"
                        perfect_matches += 1
                    else:
                        status = "❌ VARIANCE"
                        
                print(f"{pillar.upper():<15} | {metric_key:<42} | {fy_label:<7} | {str(true_val):<15} | {str(ai_val):<12} | {status}")
                
        print("-"*115)
        
    accuracy_pct = (perfect_matches / total_fields) * 100 if total_fields > 0 else 0
    print(f"📈 GEMMA 4 12B TOTAL SYSTEM QUALITY SCORE: {accuracy_pct:.1f}% OVERALL ACCURACY")
    print("="*115 + "\n")

if __name__ == "__main__":
    run_master_gemma_scorecard()