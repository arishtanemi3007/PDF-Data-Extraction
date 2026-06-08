import os
import json
import re
import pdfplumber
import ollama
from reconcile_engine import dynamic_semantic_page_router

def run_isolated_ghg_agent():
    pdf_source = "Data/incoming_pdfs/infy_principle6.pdf"
    
    if not os.path.exists(pdf_source):
        print(f"❌ Target document missing at: {pdf_source}")
        return
        
    # Programmatic front-end routing pass
    routing_map = dynamic_semantic_page_router(pdf_source)
    target_page_idx = routing_map.get("GHG Emissions")
    
    if target_page_idx is None:
        print("❌ GHG Emissions anchor missing from PDF. Aborting execution.")
        return

    # Slicing the context window exclusively to the carbon accounting page
    with pdfplumber.open(pdf_source) as pdf:
        context_text = pdf.pages[target_page_idx].extract_text()

    print(f"\n✂️ Isolated single-page text segment pulled successfully (Page {target_page_idx + 1}).")
    
    prompt = f"""
    You are a specialized corporate sustainability auditor focusing strictly on Carbon Accounting and Greenhouse Gas (GHG) Footprint Records.
    
    CONTEXT DOCUMENT TEXT SECTOR FROM PDF:
    \"\"\"
    {context_text}
    \"\"\"
    
    INSTRUCTION:
    Locate the greenhouse gas emissions matrix and extract the total metrics for both the Current Financial Year (2024-25) and the Previous Financial Year (2023-24) for these exact parameters:
    1. Gross Scope 1 emissions (Direct emissions, often itemized as Metric tonnes of CO2 equivalent)
    2. Gross Scope 2 emissions (Indirect emissions from purchased electricity, in Metric tonnes of CO2 equivalent)

    You must format and return your extractions using EXACTLY these JSON keys:
    {{
        "chnohfcspfcssfo": {{"DCYMain": <value_1>, "DPYMain": <value_2>}},
        "ghgintocochnohfcspfcssfa": {{"DCYMain": <value_3>, "DPYMain": <value_4>}}
    }}
    
    CRITICAL RULES:
    1. Extract both Current Year (2024-25 to "DCYMain") and Previous Year (2023-24 to "DPYMain") values exactly as they appear in the text.
    2. If a value is missing, written as a hyphen (-), or 'NIL', return null.
    3. Output your response ONLY as a valid, parsable JSON object. No prose, no markdown code fencing blocks.
    4. CRITICAL: Extract values EXACTLY as they appear in the text. If a metric cannot be found with absolute mathematical certainty, you MUST return null for that key.
    """
    
    print(f"\n🧠 Sending isolated carbon payload to DeepSeek-R1:8b...")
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
        
        output_path = "Data/output_reports/agent_ghg_output.json"
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "w") as f:
            json.dump(extracted_data, f, indent=4)
            
        print(f"✅ Success! Isolated Carbon accounting data saved cleanly to: {output_path}")
        
    except Exception as e:
        print(f"\n❌ GHG Agent transaction execution failed: {str(e)}")

if __name__ == "__main__":
    run_isolated_ghg_agent()