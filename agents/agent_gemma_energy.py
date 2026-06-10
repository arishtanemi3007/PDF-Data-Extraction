import os
import json
import time
import pdfplumber
import ollama
from reconcile_engine import dynamic_semantic_page_router

def run_energy_agent():
    pdf_source = "Data/incoming_pdfs/infy_principle6.pdf"
    output_path = "Data/output_reports/agent_gemma_energy_output.json"
    
    if not os.path.exists(pdf_source):
        print(f"❌ Target document missing at: {pdf_source}")
        return
        
    print("🎯 [ENERGY AGENT] Activating Front-End Semantic Router...")
    routing_map = dynamic_semantic_page_router(pdf_source)
    target_page_idx = routing_map.get("Energy")
    
    if target_page_idx is None:
        print("❌ Energy anchor could not be resolved by the router. Exiting.")
        return
        
    print(f"✂️ [ENERGY AGENT] Slicing out Page {target_page_idx + 1} from document context...")
    with pdfplumber.open(pdf_source) as pdf:
        context_slice = pdf.pages[target_page_idx].extract_text()

    print(f"🎬 [ENERGY AGENT] Initializing Sliced Gemma 4 12B Comprehensive Multi-Section Extraction...")
    start_time = time.time()
    
    try:
        # Full structural schema covering every single line item in the provided table text
        response_stream = ollama.chat(
            model='gemma4:12b',
            format='json',
            messages=[
                {
                    "role": "system",
                    "content": """You are an elite corporate ESG auditor. Extract energy metrics from the provided text and map them into this JSON schema structure exactly:
                    {
                        "from_renewable_sources": {
                            "total_electricity_consumption_a": {"DCYMain": null, "DPYMain": null},
                            "total_fuel_consumption_b": {"DCYMain": null, "DPYMain": null},
                            "energy_consumption_through_other_sources_c": {"DCYMain": null, "DPYMain": null},
                            "total_energy_consumption_renewable_abc": {"DCYMain": null, "DPYMain": null}
                        },
                        "from_non_renewable_sources": {
                            "total_electricity_consumption_d": {"DCYMain": null, "DPYMain": null},
                            "total_fuel_consumption_e": {"DCYMain": null, "DPYMain": null},
                            "energy_consumption_through_other_sources_f": {"DCYMain": null, "DPYMain": null},
                            "total_energy_consumed_non_renewable_def": {"DCYMain": null, "DPYMain": null}
                        },
                        "aggregated_totals": {
                            "total_energy_consumed_overall": {"DCYMain": null, "DPYMain": null}
                        },
                        "energy_intensity_metrics": {
                            "energy_intensity_per_rupee_of_turnover": {"DCYMain": null, "DPYMain": null},
                            "energy_intensity_per_rupee_of_turnover_adjusted_for_ppp": {"DCYMain": null, "DPYMain": null},
                            "energy_intensity_in_terms_of_physical_output": {"DCYMain": null, "DPYMain": null}
                        }
                    }
                    Output ONLY valid, raw JSON. Do not include markdown code blocks, summaries, or conversational commentary."""
                },
                {
                    "role": "user",
                    "content": f"Carefully analyze the disclosure text. It contains sections for 'From renewable sources' (A, B, C) and 'From non-renewable sources' (D, E, F), followed by overall totals and intensity metrics. Extract the values for Fiscal 2025 as 'DCYMain' and Fiscal 2024 as 'DPYMain'. Here is the text:\n\n{context_slice}"
                }
            ],
            options={'temperature': 0.0},
            stream=True
        )
        
        full_json_output = ""
        for chunk in response_stream:
            token = chunk.get('message', {}).get('content', '')
            full_json_output += token
            print(token, end='', flush=True)
        print("\n" + "-"*80)
        
        parsed_data = json.loads(full_json_output.strip())
        
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "w") as f:
            json.dump(parsed_data, f, indent=4)
            
        print(f"✅ [ENERGY AGENT] Comprehensive multi-section extraction complete in {time.time() - start_time:.2f} seconds!")
        print(f"💾 File written successfully to: {output_path}")
        
    except Exception as e:
        print(f"❌ [ENERGY AGENT] Execution failed: {str(e)}")

if __name__ == "__main__":
    run_energy_agent()