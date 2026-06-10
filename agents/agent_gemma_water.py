import os
import json
import time
import re
import pdfplumber
import ollama
from reconcile_engine import dynamic_semantic_page_router

def run_water_agent():
    pdf_source = "Data/incoming_pdfs/infy_principle6.pdf"
    json_path = "Data/output_reports/agent_gemma_water_output.json"
    
    if not os.path.exists(pdf_source):
        print(f"❌ Target document missing at: {pdf_source}")
        return
        
    print("🎯 [WATER AGENT] Activating Front-End Semantic Router...")
    routing_map = dynamic_semantic_page_router(pdf_source)
    target_page_idx = routing_map.get("Water")
    
    if target_page_idx is None:
        print("❌ Water anchor could not be resolved by the router. Exiting.")
        return
        
    print(f"✂️ [WATER AGENT] Slicing out Page {target_page_idx + 1} from document context...")
    with pdfplumber.open(pdf_source) as pdf:
        context_slice = pdf.pages[target_page_idx].extract_text()

    if not context_slice or context_slice.strip() == "":
        print("❌ Sliced text context is completely empty. Layout extraction issue.")
        return

    print(f"🎬 [WATER AGENT] Initializing Sliced Gemma 4 12B Raw Completion Engine...")
    start_time = time.time()
    
    # CRITICAL STRATEGY CHANGE: We use standard text injection to completely bypass the buggy chat engine templates
    raw_prompt = f"""### SYSTEM INSTRUCTIONS
You are an elite corporate ESG auditor. Extract water metrics from the provided data text and map them into this JSON schema structure exactly:
{{
    "water_withdrawal_by_source_kilolitres": {{
        "surface_water_i": {{"DCYMain": null, "DPYMain": null}},
        "groundwater_ii": {{"DCYMain": null, "DPYMain": null}},
        "third_party_water_iii": {{"DCYMain": null, "DPYMain": null}},
        "seawater_desalinated_water_iv": {{"DCYMain": null, "DPYMain": null}},
        "others_v": {{"DCYMain": null, "DPYMain": null}}
    }},
    "aggregated_totals_kilolitres": {{
        "total_volume_of_water_withdrawal_i_to_v": {{"DCYMain": null, "DPYMain": null}},
        "total_volume_of_water_consumption": {{"DCYMain": null, "DPYMain": null}}
    }},
    "water_intensity_metrics": {{
        "water_intensity_per_rupee_of_turnover": {{"DCYMain": null, "DPYMain": null}},
        "water_intensity_optional": {{"DCYMain": null, "DPYMain": null}}
    }}
}}
Output ONLY the raw JSON string. Do not write markdown wrapping fences or introductory summaries.

### DATA TEXT CONTEXT FROM CORPORATE REPORT
{context_slice}

### EXTRACTION REQUEST
Analyze the text context above. Extract the values for all listed parameters. Map Current Year values to 'DCYMain' and Previous Year values to 'DPYMain'. If a row parameter is omitted, Nil, or 0, explicitly map it as 0 or 'N/A'.
JSON OUTPUT:"""

    try:
        # Bypassing ollama.chat to neutralize the context prefill template crash
        response_stream = ollama.generate(
            model='gemma4:12b',
            prompt=raw_prompt,
            options={
                'temperature': 0.0,
                'num_ctx': 8192 # Lock the context window ceiling securely
            },
            stream=True
        )
        
        full_output = ""
        for chunk in response_stream:
            token = chunk.get('response', '')
            full_output += token
            print(token, end='', flush=True)
        print("\n" + "-"*80)
        
        clean_str = full_output.strip()
        if not clean_str:
            raise ValueError("Model returned an empty completion token stream.")

        # Strip out markdown formatting artifacts if the model prints them naturally
        clean_str = re.sub(r'```json|```', '', clean_str).strip()

        # Isolate the clean JSON data frame block boundaries
        json_match = re.search(r'(\{.*\})', clean_str, re.DOTALL)
        final_json = json_match.group(1) if json_match else clean_str
        
        parsed_data = json.loads(final_json)
        
        os.makedirs(os.path.dirname(json_path), exist_ok=True)
        with open(json_path, "w") as f:
            json.dump(parsed_data, f, indent=4)
            
        print(f"💾 Step 1 Complete: Structural JSON written to: {json_path}")
        print(f"✅ [WATER AGENT] Comprehensive completion run complete in {time.time() - start_time:.2f} seconds!")
        
    except json.JSONDecodeError as jde:
        print(f"\n❌ JSON Parsing Error: {str(jde)}")
        print(f"📋 Raw output payload that failed compilation:\n{full_output}")
    except Exception as e:
        print(f"\n❌ [WATER AGENT] Pipeline completion execution failed: {str(e)}")

if __name__ == "__main__":
    run_water_agent()