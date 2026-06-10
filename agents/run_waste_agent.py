import os
import json
import re
import pdfplumber
import ollama
from reconcile_engine import dynamic_semantic_page_router

def run_isolated_waste_agent():
    pdf_source = "Data/incoming_pdfs/infy_principle6.pdf"
    
    if not os.path.exists(pdf_source):
        print(f"❌ Target document missing at: {pdf_source}")
        return
        
    # Programmatic front-end semantic routing pass
    routing_map = dynamic_semantic_page_router(pdf_source)
    target_page_idx = routing_map.get("Waste")
    
    # Fallback safety check handled by the router
    if target_page_idx is None:
        print("⚠️ Waste anchor missing. Utilizing fallback page boundary (Page 5)...")
        target_page_idx = 4 # 0-indexed Page 5
        
    with pdfplumber.open(pdf_source) as pdf:
        context_text = pdf.pages[target_page_idx].extract_text()

    print(f"\n✂️ Isolated single-page text segment pulled successfully (Page {target_page_idx + 1}).")
    
    prompt = f"""
    You are a specialized corporate sustainability auditor focusing strictly on Circular Economy Material Balances and Waste Management tracking.
    
    CONTEXT DOCUMENT TEXT SECTOR FROM PDF:
    \"\"\"
    {context_text}
    \"\"\"
    
    INSTRUCTION:
    Locate the waste generated metrics table and extract the total weights for both the Current Financial Year (2024-25) and the Previous Financial Year (2023-24) for these exact categories:
    1. Plastic waste (labeled as ualplasticwastea)
    2. E-waste (labeled as epewasteb)
    3. Biomedical waste (labeled as biomedicalwastec)
    4. Construction and demolition waste (labeled as constructionanddemolitionwasted)
    5. Battery waste (labeled as batterywastee)
    6. Total waste generated (The sum totals of categories a+b+c+d+e+f+g+h, labeled as totalabcdefgh)

    You must format and return your extractions using EXACTLY these JSON keys:
    {{
        "ualplasticwastea": {{"DCYMain": <value_1>, "DPYMain": <value_2>}},
        "epewasteb": {{"DCYMain": <value_3>, "DPYMain": <value_4>}},
        "biomedicalwastec": {{"DCYMain": <value_5>, "DPYMain": <value_6>}},
        "constructionanddemolitionwasted": {{"DCYMain": <value_7>, "DPYMain": <value_8>}},
        "batterywastee": {{"DCYMain": <value_9>, "DPYMain": <value_10>}},
        "totalabcdefgh": {{"DCYMain": <value_11>, "DPYMain": <value_12>}}
    }}
    
    CRITICAL RULES:
    1. Extract values exactly as they are printed in the text matrix. Look closely for small decimals or values written as zero/NIL.
    2. Map the Current Year (2024-25) to "DCYMain" and the Previous Year (2023-24) to "DPYMain".
    3. If a metric value is written as a hyphen (-), 'NIL', or is missing entirely from the matrix layout, return null.
    4. Output your response ONLY as a valid, parsable JSON object. No prose explanation, no code fencing blocks.
    5. CRITICAL: Extract values EXACTLY as they appear in the text. If a metric cannot be found with absolute mathematical certainty, you MUST return null for that key. Do not calculate or assume values.
    """
    
    print(f"\n🧠 Sending isolated waste payload to DeepSeek-R1:8b...")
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
        
        output_path = "Data/output_reports/agent_waste_output.json"
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "w") as f:
            json.dump(extracted_data, f, indent=4)
            
        print(f"✅ Success! Isolated Waste life-cycle data saved cleanly to: {output_path}")
        
    except Exception as e:
        print(f"\n❌ Waste Agent transaction execution failed: {str(e)}")

if __name__ == "__main__":
    run_isolated_waste_agent()