import os
import json
import re
import pdfplumber
import ollama
from reconcile_engine import dynamic_semantic_page_router

def run_isolated_water_agent():
    pdf_source = "Data/incoming_pdfs/infy_principle6.pdf"
    
    if not os.path.exists(pdf_source):
        print(f"❌ Target document missing at: {pdf_source}")
        return
        
    # Programmatic front-end routing
    routing_map = dynamic_semantic_page_router(pdf_source)
    target_page_idx = routing_map.get("Water")
    
    if target_page_idx is None:
        print("❌ Water anchor missing from PDF. Aborting execution.")
        return

    # Slicing the context window to a single page segment
    with pdfplumber.open(pdf_source) as pdf:
        context_text = pdf.pages[target_page_idx].extract_text()

    print(f"\n✂️ Isolated single-page text segment pulled successfully (Page {target_page_idx + 1}).")
    
    prompt = f"""
    You are a specialized corporate sustainability auditor focusing strictly on Hydrological Resource Auditing and Water Balancing.
    
    CONTEXT DOCUMENT TEXT SECTOR FROM PDF:
    \"\"\"
    {context_text}
    \"\"\"
    
    INSTRUCTION:
    Locate the water metrics table and extract the following data values for both the Current Financial Year (2024-25) and the Previous Financial Year (2023-24):
    1. Surface water withdrawal (often labeled as item (i) or (a) under Surface water)
    2. Groundwater withdrawal (item (ii) or (b) Groundwater)
    3. Third-party water withdrawal (item (iii) or (c) Third-party water)
    4. Total volume of water withdrawal (The combined sum of i + ii + iii)
    5. Total volume of water consumption (Often explicitly labeled as Total Volume of Water Consumption)

    You must format and return your extractions using EXACTLY these JSON keys:
    {{
        "isurfacewaterd": {{"DCYMain": <value_1>, "DPYMain": <value_2>}},
        "iigroundwaterst": {{"DCYMain": <value_3>, "DPYMain": <value_4>}},
        "iiithirdpartywaterna": {{"DCYMain": <value_5>, "DPYMain": <value_6>}},
        "totalvolumeofwaterwithdrawaliiiiiiivvor": {{"DCYMain": <value_7>, "DPYMain": <value_8>}},
        "totalvolumeofwaterconsumptioninkilolitres": {{"DCYMain": <value_9>, "DPYMain": <value_10>}}
    }}
    
    CRITICAL RULES:
    1. Look carefully at the values. Extract them exactly as they are printed in the text matrix.
    2. Map the Current Year (2024-25) to "DCYMain" and the Previous Year (2023-24) to "DPYMain".
    3. If a value is missing, written as a hyphen (-), or 'NIL', return null.
    4. Output your response ONLY as a valid, parsable JSON object. No narrative explanation, no code fencing.
    5. CRITICAL: Extract values EXACTLY as they appear in the text. If a metric cannot be found with absolute mathematical certainty in the provided text block, you MUST return null for that key. Do not calculate, extrapolate, or assume any values.
    6. CRITICAL DIGIT LENGTH PROTECTION: Do not truncate or drop digits from the end of numbers. Double check that every extracted value contains the EXACT same number of digits as printed in the text matrix (e.g., if the text shows a 7-digit number like 1995892, you must NOT return a 6-digit number like 199589).
    """
    
    print(f"\n🧠 Sending isolated payload to DeepSeek-R1:8b...")
    print(f"🎬 [LIVE TOKEN MONITOR - STREAMING AGENT REASONING LOGS]:\n")
    
    try:
        response_stream = ollama.generate(
            model='deepseek-r1:8b',
            prompt=prompt,
            options={'temperature': 0.0},
            stream=True
        )
        
        full_output = ""
        for chunk in response_stream:
            token = chunk.get('response', '')
            full_output += token
            print(token, end='', flush=True)
        print("\n" + "-"*60)
        
        clean_json_str = re.sub(r'<think>.*?</think>', '', full_output, flags=re.DOTALL).strip()
        json_match = re.search(r'(\{.*\})', clean_json_str, re.DOTALL)
        final_json_str = json_match.group(1) if json_match else clean_json_str
        
        extracted_data = json.loads(final_json_str)
        
        output_path = "Data/output_reports/agent_water_output.json"
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "w") as f:
            json.dump(extracted_data, f, indent=4)
            
        print(f"✅ Success! Isolated Water data saved cleanly to: {output_path}")
        
    except Exception as e:
        print(f"\n❌ Water Agent transaction execution failed: {str(e)}")

if __name__ == "__main__":
    run_isolated_water_agent()