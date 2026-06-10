import os
import json
import time
import re
import pdfplumber
import ollama
from reconcile_engine import dynamic_semantic_page_router

def run_zld_agent():
    pdf_source = "Data/incoming_pdfs/infy_principle6.pdf"
    json_path = "Data/output_reports/agent_gemma_zld_output.json"
    
    if not os.path.exists(pdf_source):
        print(f"❌ Target document missing at: {pdf_source}")
        return
        
    print("🎯 [ZLD/DISCHARGE AGENT] Activating Front-End Semantic Router...")
    routing_map = dynamic_semantic_page_router(pdf_source)
    target_page_idx = routing_map.get("Water")
    
    if target_page_idx is None:
        print("❌ Water/Discharge context space could not be resolved. Exiting.")
        return
        
    print(f"✂️ [ZLD/DISCHARGE AGENT] Slicing out Page {target_page_idx + 1} from document context...")
    with pdfplumber.open(pdf_source) as pdf:
        context_slice = pdf.pages[target_page_idx].extract_text()

    print(f"🎬 [ZLD/DISCHARGE AGENT] Initializing Sliced Gemma 4 12B Dual Matrix & Reasoning Engine...")
    start_time = time.time()
    
    # Fully expanded standard schema following the official SEBI Question 4 disclosure requirements
    raw_prompt = f"""### SYSTEM INSTRUCTIONS
You are an elite corporate ESG auditor. Extract water discharge metrics and qualitative mechanisms from the provided text and map them into this JSON schema structure exactly:
{{
    "water_discharge_by_destination_kilolitres": {{
        "to_surface_water_i": {{
            "no_treatment": {{"DCYMain": null, "DPYMain": null}},
            "with_treatment": {{"DCYMain": null, "DPYMain": null}}
        }},
        "to_groundwater_ii": {{
            "no_treatment": {{"DCYMain": null, "DPYMain": null}},
            "with_treatment": {{"DCYMain": null, "DPYMain": null}}
        }},
        "to_seawater_iii": {{
            "no_treatment": {{"DCYMain": null, "DPYMain": null}},
            "with_treatment": {{"DCYMain": null, "DPYMain": null}}
        }},
        "sent_to_third_parties_iv": {{
            "no_treatment": {{"DCYMain": null, "DPYMain": null}},
            "with_treatment": {{"DCYMain": null, "DPYMain": null}}
        }},
        "others_v": {{
            "no_treatment": {{"DCYMain": null, "DPYMain": null}},
            "with_treatment": {{"DCYMain": null, "DPYMain": null}}
        }},
        "total_water_discharged": {{"DCYMain": null, "DPYMain": null}}
    }},
    "zero_liquid_discharge_synthesis": {{
        "has_entity_implemented_zld": "Yes / No / Implicitly Achieved via 100% Recycling",
        "auditor_reasoning_details": "Synthesize why the numbers above are 0 or NA based on text footnotes or surrounding text narrative."
    }}
}}
Output ONLY the raw JSON string inside your execution boundary. Do not include markdown code fence formatting or introductory text.

### DATA TEXT CONTEXT FROM CORPORATE REPORT
{context_slice}

### EXTRACTION ACTION PROTOCOL
1. Carefully match the standard rows for water discharge by destination.
2. Map Fiscal 2025/Current Year to 'DCYMain' and Fiscal 2024/Previous Year to 'DPYMain'.
3. If values are listed as "NA", "Nil", "0", or are left blank because of a footnote, map them explicitly as "NA" or 0—do not drop the structural key container.
4. Read any text footnotes or text blocks under the table to compile the "zero_liquid_discharge_synthesis".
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
            
        print(f"💾 Step 1 Complete: Multi-Matrix JSON written to: {json_path}")
        print(f"✅ [ZLD/DISCHARGE AGENT] High-Cap Compliance pass complete in {time.time() - start_time:.2f} seconds!")
        
    except json.JSONDecodeError as jde:
        print(f"\n❌ JSON Parsing Error: {str(jde)}")
        print(f"📋 Raw output payload that failed compilation:\n{full_output}")
    except Exception as e:
        print(f"\n❌ [ZLD/DISCHARGE AGENT] Pipeline execution failed: {str(e)}")

if __name__ == "__main__":
    run_zld_agent()