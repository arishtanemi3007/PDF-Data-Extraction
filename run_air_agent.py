import os
import json
import re
import pdfplumber
import ollama
from reconcile_engine import dynamic_semantic_page_router

def run_isolated_air_agent():
    pdf_source = "Data/incoming_pdfs/infy_principle6.pdf"
    
    if not os.path.exists(pdf_source):
        print(f"❌ Target document missing at: {pdf_source}")
        return
        
    # Programmatic semantic routing pass
    routing_map = dynamic_semantic_page_router(pdf_source)
    target_page_idx = routing_map.get("Air Emissions")
    
    if target_page_idx is None:
        print("❌ Air Emissions anchor missing from PDF. Aborting execution.")
        return

    # Slice out only the target physical page text block
    with pdfplumber.open(pdf_source) as pdf:
        context_text = pdf.pages[target_page_idx].extract_text()

    print(f"\n✂️ Isolated single-page text segment pulled successfully (Page {target_page_idx + 1}).")
    
    prompt = f"""
    You are a specialized corporate sustainability auditor focusing strictly on Atmospheric Pollutant Logs and Non-GHG Air Emissions.
    
    CONTEXT DOCUMENT TEXT SECTOR FROM PDF:
    \"\"\"
    {context_text}
    \"\"\"
    
    INSTRUCTION:
    Locate the air emissions table and extract the absolute total weight values for both the Current Financial Year (2024-25) and the Previous Financial Year (2023-24) for these exact parameters:
    1. NOx (frequently listed as NOx or Nitrogen oxides, output in Kilograms)
    2. SOx (frequently listed as SOx or Sulphur oxides, output in Kilograms)
    3. Particulate Matter / PM (frequently listed as PM or Particulate matter, output in Kilograms)

    You must format and return your extractions using EXACTLY these JSON keys:
    {{
        "noxkg": {{"DCYMain": <value_1>, "DPYMain": <value_2>}},
        "soxkg": {{"DCYMain": <value_3>, "DPYMain": <value_4>}},
        "particulatematterpmkg": {{"DCYMain": <value_5>, "DPYMain": <value_6>}}
    }}
    
    CRITICAL RULES:
    1. Extract both Current Year (2024-25 to "DCYMain") and Previous Year (2023-24 to "DPYMain") values exactly as they are written in the text.
    2. If a metric value is written as a hyphen (-), 'NIL', or missing, return null.
    3. Output your response ONLY as a valid, parsable JSON object. No narrative explanation, no markdown code fencing.
    4. CRITICAL: Extract values EXACTLY as they appear in the text. If a metric cannot be found with absolute mathematical certainty, you MUST return null for that key. Do not calculate or extrapolate any values.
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
        
        output_path = "Data/output_reports/agent_air_output.json"
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "w") as f:
            json.dump(extracted_data, f, indent=4)
            
        print(f"✅ Success! Isolated Air Emissions data saved cleanly to: {output_path}")
        
    except Exception as e:
        print(f"\n❌ Air Agent transaction execution failed: {str(e)}")

if __name__ == "__main__":
    run_isolated_air_agent()