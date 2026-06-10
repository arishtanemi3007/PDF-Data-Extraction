import os
import json
import re
import pdfplumber
import ollama
from reconcile_engine import dynamic_semantic_page_router, clean_and_extract_numeric_tokens, normalize_text_key

def run_isolated_energy_agent():
    # FIXED: Updated case to match your specific filename convention
    pdf_source = "Data/incoming_pdfs/infy_principle6.pdf"
    
    if not os.path.exists(pdf_source):
        print(f"❌ Target document missing at: {pdf_source}. Checking directory content...")
        return
        
    # Run our front-end semantic page router to locate the target page index
    routing_map = dynamic_semantic_page_router(pdf_source)
    target_page_idx = routing_map.get("Energy")
    
    if target_page_idx is None:
        print("❌ Energy anchor missing from PDF. Aborting execution.")
        return

    # Extract text exclusively for this page to minimize token footprint
    with pdfplumber.open(pdf_source) as pdf:
        context_text = pdf.pages[target_page_idx].extract_text()

    print(f"\n✂️ Isolated single-page text segment pulled successfully (Page {target_page_idx + 1}).")
    
    prompt = f"""
    You are a specialized corporate sustainability auditor focusing strictly on Energy Consumption Analytics.
    
    CONTEXT DOCUMENT TEXT SECTOR FROM PDF:
    \"\"\"
    {context_text}
    \"\"\"
    
    INSTRUCTION:
    Extract 'totalelectricityconsumptiona', 'totalfuelconsumptionb', 'totalenergyconsumptionabc', 
    'totalelectricityconsumptiond', and 'totalfuelconsumptione'.
    Return exactly this JSON layout structure:
    {{
        "totalelectricityconsumptiona": {{"DCYMain": 123, "DPYMain": 123}},
        "totalfuelconsumptionb": {{"DCYMain": 123, "DPYMain": 123}},
        "totalenergyconsumptionabc": {{"DCYMain": 123, "DPYMain": 123}},
        "totalelectricityconsumptiond": {{"DCYMain": 123, "DPYMain": 123}},
        "totalfuelconsumptione": {{"DCYMain": 123, "DPYMain": 123}}
    }}
    
    CRITICAL RULES:
    1. Extract both Current Year (CY as DCYMain) and Previous Year (PY as DPYMain) values as raw float/int numbers.
    2. If a value is 'NIL', 'N/A', or missing, return null.
    3. Output your response ONLY as a valid, parsable JSON object. 
    4. Absolutely NO text prose, NO markdown blocks, and NO markdown code formatting fencing. Just the raw JSON string.
    """
    
    print(f"\n🧠 Sending isolated payload to DeepSeek-R1:8b...")
    print(f"🎬 [LIVE TOKEN MONITOR - STREAMING AGENT REASONING LOGS]:\n")
    
    try:
        # Activated stream chunk routing to prevent terminal freeze states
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
            print(token, end='', flush=True) # Forces instant printing to screen
        print("\n" + "-"*60)
        
        # Clean out DeepSeek's internal thinking blocks cleanly
        clean_json_str = re.sub(r'<think>.*?</think>', '', full_output, flags=re.DOTALL).strip()
        json_match = re.search(r'(\{.*\})', clean_json_str, re.DOTALL)
        final_json_str = json_match.group(1) if json_match else clean_json_str
        
        extracted_data = json.loads(final_json_str)
        
        output_path = "Data/output_reports/agent_energy_output.json"
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "w") as f:
            json.dump(extracted_data, f, indent=4)
            
        print(f"✅ Success! Isolated Energy data saved cleanly to: {output_path}")
        
    except Exception as e:
        print(f"\n❌ Energy Agent transaction execution failed: {str(e)}")

if __name__ == "__main__":
    run_isolated_energy_agent()