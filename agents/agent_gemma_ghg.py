import os
import json
import time
import re
import pdfplumber
import ollama
from reconcile_engine import dynamic_semantic_page_router

def run_ghg_agent():
    pdf_source = "Data/incoming_pdfs/infy_principle6.pdf"
    json_path = "Data/output_reports/agent_gemma_ghg_output.json"
    
    if not os.path.exists(pdf_source):
        print(f"❌ Target document missing at: {pdf_source}")
        return
        
    print("🎯 [GHG AGENT] Activating Front-End Semantic Router...")
    routing_map = dynamic_semantic_page_router(pdf_source)
    target_page_idx = routing_map.get("GHG Emissions")
    
    if target_page_idx is None:
        print("❌ GHG Emissions anchor could not be resolved by the router. Exiting.")
        return
        
    print(f"✂️ [GHG AGENT] Slicing out Page {target_page_idx + 1} from document context...")
    with pdfplumber.open(pdf_source) as pdf:
        context_slice = pdf.pages[target_page_idx].extract_text()

    if not context_slice or context_slice.strip() == "":
        print("❌ Sliced text context is completely empty. Layout extraction issue.")
        return

    print(f"🎬 [GHG AGENT] Initializing Sliced Gemma 4 12B Self-Expanding Schema Engine...")
    start_time = time.time()
    
    # 🌟 CRITICAL UPGRADE: The JSON schema now includes a dynamic self-expanding 'additional_disclosed_metrics' block
    raw_prompt = f"""### SYSTEM INSTRUCTIONS
You are an elite corporate ESG auditor. Extract greenhouse gas (GHG) metrics from the provided text data. 

You must map your extractions into this self-expanding JSON schema structure exactly:
{{
    "ghg_emissions_scope_1_2": {{
        "total_scope_1_emissions": {{
            "total_value": {{"unit": "Metric tonnes of CO2 equivalent", "DCYMain": null, "DPYMain": null}},
            "breakup_if_available": {{
                "co2": {{"DCYMain": null, "DPYMain": null}},
                "ch4": {{"DCYMain": null, "DPYMain": null}},
                "n2o": {{"DCYMain": null, "DPYMain": null}},
                "hfcs": {{"DCYMain": null, "DPYMain": null}},
                "pfcs": {{"DCYMain": null, "DPYMain": null}},
                "sf6": {{"DCYMain": null, "DPYMain": null}},
                "nf3": {{"DCYMain": null, "DPYMain": null}}
            }}
        }},
        "total_scope_2_emissions": {{
            "total_value": {{"unit": "Metric tonnes of CO2 equivalent", "DCYMain": null, "DPYMain": null}},
            "breakup_if_available": {{
                "co2": {{"DCYMain": null, "DPYMain": null}},
                "ch4": {{"DCYMain": null, "DPYMain": null}},
                "n2o": {{"DCYMain": null, "DPYMain": null}},
                "hfcs": {{"DCYMain": null, "DPYMain": null}},
                "pfcs": {{"DCYMain": null, "DPYMain": null}},
                "sf6": {{"DCYMain": null, "DPYMain": null}},
                "nf3": {{"DCYMain": null, "DPYMain": null}}
            }}
        }},
        "standard_intensity_metrics": {{
            "total_scope_1_and_2_per_rupee_of_turnover": {{"unit": "Metric tonnes of CO2 equivalent per Rupee", "DCYMain": null, "DPYMain": null}}
        }},
        "additional_disclosed_metrics": [
            {{
                "parameter_name": "Extract exact row text name for any additional intensity/GHG rows found in the section table that are not mapped above",
                "unit": "Extract explicit column unit used",
                "DCYMain": "Current Year Value",
                "DPYMain": "Previous Year Value"
            }}
        ]
    }}
}}
Output ONLY the raw JSON string inside your execution boundary. Do not include markdown code blocks, labels, or notes.

### DATA TEXT CONTEXT FROM CORPORATE REPORT
{context_slice}

### EXTRACTION PROTOCOL
1. Extract standard Total Scope 1, Scope 2, and Turnover Intensity values.
2. Actively audit the text for other intensity metrics (e.g., PPP-adjusted turnover intensities, physical output parameters, capitalization scales).
3. If any row item in the text table remains uncollected, dynamically build an object entry for it and append it to the 'additional_disclosed_metrics' array list.
4. Capture raw precision decimals exactly as written (e.g., 0.000000029). Do not truncate or round them.
JSON OUTPUT:"""

    try:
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
            
        print(f"💾 Step 1 Complete: Adaptive JSON payload safely written to: {json_path}")
        print(f"✅ [GHG AGENT] Adaptive extraction run complete in {time.time() - start_time:.2f} seconds!")
        
    except json.JSONDecodeError as jde:
        print(f"\n❌ JSON Parsing Error: {str(jde)}")
        print(f"📋 Raw output payload that failed compilation:\n{full_output}")
    except Exception as e:
        print(f"\n❌ [GHG AGENT] Pipeline execution failed: {str(e)}")

if __name__ == "__main__":
    run_ghg_agent()