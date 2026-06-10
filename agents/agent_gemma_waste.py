import os
import json
import time
import re
import pdfplumber
import ollama

def run_waste_agent():
    pdf_source = "Data/incoming_pdfs/infy_principle6.pdf"
    json_path = "Data/output_reports/agent_gemma_waste_output.json"
    
    if not os.path.exists(pdf_source):
        print(f"❌ Target document missing at: {pdf_source}")
        return
        
    print("🎯 [WASTE AGENT] Initializing Fixed Target Slicing...")
    target_page_idx = 4 
    
    with pdfplumber.open(pdf_source) as pdf:
        context_slice = pdf.pages[target_page_idx].extract_text()

    if not context_slice or context_slice.strip() == "":
        print("❌ Sliced text context is completely empty. Layout extraction issue.")
        return

    print(f"🎬 [WASTE AGENT] Activating Sequential Question Extraction Engine...")
    start_time = time.time()
    
    # 🌟 CRITICAL RE-ARCHITECTURE: We rebuild the schema to follow the absolute sequential reality of the BRSR table rows
    raw_prompt = f"""### SYSTEM INSTRUCTIONS
You are an elite corporate ESG auditor. Your task is to identify Question 9 regarding waste management and extract EVERY SINGLE row parameter value disclosed under it sequentially. Do not skip rows, intensities, or macro totals.

You must map your findings into this sequential JSON structure exactly:
{{
    "question_9_waste_management_ledger": {{
        "waste_generation_and_intensity": {{
            "plastic_waste_a": {{"DCYMain": null, "DPYMain": null}},
            "e_waste_b": {{"DCYMain": null, "DPYMain": null}},
            "bio_medical_waste_c": {{"DCYMain": null, "DPYMain": null}},
            "construction_demolition_waste_d": {{"DCYMain": null, "DPYMain": null}},
            "battery_waste_e": {{"DCYMain": null, "DPYMain": null}},
            "radioactive_waste_f": {{"DCYMain": null, "DPYMain": null}},
            "other_hazardous_waste_g": {{"specification": null, "DCYMain": null, "DPYMain": null}},
            "other_non_hazardous_waste_h": {{"specification": null, "DCYMain": null, "DPYMain": null}},
            "total_waste_generated_a_to_h": {{"DCYMain": null, "DPYMain": null}},
            "waste_intensity_per_rupee_of_turnover": {{"DCYMain": null, "DPYMain": null}},
            "waste_intensity_per_rupee_of_turnover_ppp_adjusted": {{"DCYMain": null, "DPYMain": null}},
            "waste_intensity_in_terms_of_physical_output": {{"DCYMain": null, "DPYMain": null}},
            "waste_intensity_optional": {{"DCYMain": null, "DPYMain": null}}
        }},
        "waste_recovered_through_recycling_reuse_recovery": {{
            "recycled_i": {{"DCYMain": null, "DPYMain": null}},
            "reused_ii": {{"DCYMain": null, "DPYMain": null}},
            "other_recovery_operations_iii": {{"DCYMain": null, "DPYMain": null}},
            "total_waste_recovered": {{"DCYMain": null, "DPYMain": null}}
        }},
        "waste_disposed_by_nature_of_disposal_method": {{
            "incineration_i": {{"DCYMain": null, "DPYMain": null}},
            "landfilling_ii": {{"DCYMain": null, "DPYMain": null}},
            "other_disposal_operations_iii": {{"DCYMain": null, "DPYMain": null}},
            "total_waste_disposed": {{"DCYMain": null, "DPYMain": null}}
        }}
    }}
}}
Output ONLY the raw JSON string inside your execution boundary. Do not include markdown code block syntax or meta descriptions.

### DATA TEXT CONTEXT FROM CORPORATE REPORT
{context_slice}

### REASONING AND EXTRACTION STEPS
1. Read the table lines line-by-line sequentially under Question 9.
2. For "waste_generation_and_intensity", ensure you capture the "Total (A + B + C + D + E + F + G + H)" row AND the 4 intensity rows immediately beneath it.
3. For the recovery and disposal segments, map the explicit row options (i, ii, iii) and their final "Total" summation lines.
4. Convert numbers into numeric values or precise decimal strings. If listed as Nil, map to 0 or "Nil".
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
            
        print(f"💾 Step 1 Complete: Sequential JSON written to: {json_path}")
        print(f"✅ [WASTE AGENT] All sequential parameters captured in {time.time() - start_time:.2f} seconds!")
        
    except json.JSONDecodeError as jde:
        print(f"\n❌ JSON Parsing Error: {str(jde)}")
        print(f"📋 Raw output payload that failed compilation:\n{full_output}")
    except Exception as e:
        print(f"\n❌ [WASTE AGENT] Pipeline execution failed: {str(e)}")

if __name__ == "__main__":
    run_waste_agent()