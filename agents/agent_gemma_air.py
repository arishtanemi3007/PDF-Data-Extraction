import os
import json
import time
import re
import pdfplumber
import ollama
from reconcile_engine import dynamic_semantic_page_router

def run_air_agent():
    pdf_source = "Data/incoming_pdfs/infy_principle6.pdf"
    json_path = "Data/output_reports/agent_gemma_air_output.json"
    
    if not os.path.exists(pdf_source):
        print(f"❌ Target document missing at: {pdf_source}")
        return
        
    print("🎯 [AIR EMISSIONS AGENT] Activating Front-End Semantic Router...")
    routing_map = dynamic_semantic_page_router(pdf_source)
    target_page_idx = routing_map.get("Air Emissions")
    
    if target_page_idx is None:
        print("❌ Air Emissions anchor could not be resolved by the router. Exiting.")
        return
        
    print(f"✂️ [AIR EMISSIONS AGENT] Slicing out Page {target_page_idx + 1} from document context...")
    with pdfplumber.open(pdf_source) as pdf:
        context_slice = pdf.pages[target_page_idx].extract_text()

    if not context_slice or context_slice.strip() == "":
        print("❌ Sliced text context is completely empty. Layout extraction issue.")
        return

    print(f"🎬 [AIR EMISSIONS AGENT] Initializing Sliced Gemma 4 12B Raw Completion Engine...")
    start_time = time.time()
    
    # Fully expanded standard schema following the official NSE Air Emissions format
    raw_prompt = f"""### SYSTEM INSTRUCTIONS
You are an elite corporate ESG auditor. Extract air emissions data from the provided text and map them into this JSON schema structure exactly:
{{
    "air_emissions_disclosures": {{
        "nox": {{"unit": null, "DCYMain": null, "DPYMain": null}},
        "sox": {{"unit": null, "DCYMain": null, "DPYMain": null}},
        "particulate_matter_pm": {{"unit": null, "DCYMain": null, "DPYMain": null}},
        "persistent_organic_pollutants_pop": {{"unit": null, "DCYMain": null, "DPYMain": null}},
        "volatile_organic_compounds_voc": {{"unit": null, "DCYMain": null, "DPYMain": null}},
        "hazardous_air_pollutants_hap": {{"unit": null, "DCYMain": null, "DPYMain": null}},
        "others_specify": {{"label_name": null, "unit": null, "DCYMain": null, "DPYMain": null}}
    }}
}}
Output ONLY the raw JSON string inside your execution boundary. Do not write markdown wrapping fences, code blocks, or conversational text.

### DATA TEXT CONTEXT FROM CORPORATE REPORT
{context_slice}

### EXTRACTION PROTOCOL
1. Carefully locate the Air Emissions table rows for NOx, SOx, PM, POP, VOC, and HAP.
2. For each parameter, capture the explicit unit specified in the report alongside the data values.
3. Map Current Year (Fiscal 2025) to 'DCYMain' and Previous Year (Fiscal 2024) to 'DPYMain'.
4. If a parameter is reported as Nil, 0, or NA, map it explicitly as 0 or 'NA'—never drop the key.
JSON OUTPUT:"""

    try:
        # Bypassing the buggy chat API template system completely
        response_stream = ollama.generate(
            model='gemma4:12b',
            prompt=raw_prompt,
            options={
                'temperature': 0.0,
                'num_ctx': 8192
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

        clean_str = re.sub(r'```json|```', '', clean_str).strip()
        json_match = re.search(r'(\{.*\})', clean_str, re.DOTALL)
        final_json = json_match.group(1) if json_match else clean_str
        
        parsed_data = json.loads(final_json)
        
        os.makedirs(os.path.dirname(json_path), exist_ok=True)
        with open(json_path, "w") as f:
            json.dump(parsed_data, f, indent=4)
            
        print(f"💾 Step 1 Complete: Structural JSON written to: {json_path}")
        print(f"✅ [AIR EMISSIONS AGENT] Extraction run complete in {time.time() - start_time:.2f} seconds!")
        
    except json.JSONDecodeError as jde:
        print(f"\n❌ JSON Parsing Error: {str(jde)}")
        print(f"📋 Raw output payload that failed compilation:\n{full_output}")
    except Exception as e:
        print(f"\n❌ [AIR EMISSIONS AGENT] Pipeline execution failed: {str(e)}")

if __name__ == "__main__":
    run_air_agent()