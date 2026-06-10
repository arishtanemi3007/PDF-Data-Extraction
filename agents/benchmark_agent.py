import os
import json
import re
import pdfplumber
import ollama
from reconcile_engine import dynamic_semantic_page_router, clean_and_extract_numeric_tokens, normalize_text_key

def extract_single_page_text(pdf_path, page_idx):
    """Pulls text from an isolated page boundary to eliminate context fragmentation."""
    if page_idx is None:
        return ""
    with pdfplumber.open(pdf_path) as pdf:
        if page_idx < len(pdf.pages):
            return pdf.pages[page_idx].extract_text()
    return ""

def run_specialized_sub_agent(agent_name, system_role, context_text, target_keys_instruction):
    """Queries deepseek-r1:8b with a zero-temperature strict JSON payload instruction."""
    print(f"🧠 [Agent Activation] -> Initiating {agent_name}...")
    
    prompt = f"""
    You are a specialized corporate sustainability auditor focusing strictly on {system_role}.
    
    CONTEXT DOCUMENT TEXT SECTOR FROM PDF:
    \"\"\"
    {context_text}
    \"\"\"
    
    INSTRUCTION:
    {target_keys_instruction}
    
    CRITICAL RULES:
    1. Extract both Current Year (CY) and Previous Year (PY) values as raw numbers.
    2. If a value is 'NIL', 'N/A', or missing, return null.
    3. Output your response ONLY as a valid, parsable JSON object. 
    4. Absolutely NO text prose, NO markdown blocks, and NO markdown code formatting fencing (do not include ```json). Just the raw object.
    """
    
    try:
        response = ollama.generate(
            model='deepseek-r1:8b',
            prompt=prompt,
            options={'temperature': 0.0} # Absolute determinism
        )
        raw_output = response.get('response', '').strip()
        
        # Strip out DeepSeek's internal thinking monologue blocks cleanly
        clean_json_str = re.sub(r'<think>.*?</think>', '', raw_output, flags=re.DOTALL).strip()
        
        # Isolate the core JSON mapping object if any stray characters escaped
        json_match = re.search(r'(\{.*\})', clean_json_str, re.DOTALL)
        if json_match:
            return json.loads(json_match.group(1))
        else:
            return json.loads(clean_json_str)
    except Exception as e:
        print(f"⚠️ {agent_name} processing anomaly: {str(e)}")
        return {}

def execute_agent_framework_pipeline():
    pdf_source = "Data/incoming_pdfs/infy_principle6.pdf" # Fallback mapping pointer
    
    # Auto-discover if batch name conventions shift
    pdf_dir = "Data/incoming_pdfs"
    if os.path.exists(pdf_dir):
        for f in os.listdir(pdf_dir):
            if f.upper().startswith("INFY") and f.lower().endswith(".pdf"):
                pdf_source = os.path.join(pdf_dir, f)
                break

    print(f"🚀 Activating Dynamic Multi-Agent Extraction Map on: {pdf_source}")
    
    # Run the Hour 1 Front-End Semantic Router
    routing_map = dynamic_semantic_page_router(pdf_source)
    
    # Consolidated master data dictionary pool
    multi_agent_compiled_pool = {}

    # ---------------------------------------------------------------------------------
    # SUB-AGENT 1: ENERGY AUDITING ROUTINE
    # ---------------------------------------------------------------------------------
    energy_text = extract_single_page_text(pdf_source, routing_map["Energy"])
    energy_instruction = """
    Extract 'totalelectricityconsumptiona', 'totalfuelconsumptionb', 'totalenergyconsumptionabc', 
    'totalelectricityconsumptiond', and 'totalfuelconsumptione'.
    Return exactly this JSON layout:
    {"totalelectricityconsumptiona": {"DCYMain": 123, "DPYMain": 123}, ...}
    """
    sub_data = run_specialized_sub_agent("Energy sub-agent", "Energy Consumption Analytics", energy_text, energy_instruction)
    multi_agent_compiled_pool.update(sub_data)

    # ---------------------------------------------------------------------------------
    # SUB-AGENT 2: WATER BALANCING ROUTINE
    # ---------------------------------------------------------------------------------
    water_text = extract_single_page_text(pdf_source, routing_map["Water"])
    water_instruction = """
    Extract 'isurfacewaterd', 'iigroundwaterst', 'iiithirdpartywaterna', 
    'totalvolumeofwaterwithdrawaliiiiiiivvor', and 'totalvolumeofwaterconsumptioninkilolitres'.
    Return exactly this JSON layout:
    {"isurfacewaterd": {"DCYMain": 123, "DPYMain": 123}, ...}
    """
    sub_data = run_specialized_sub_agent("Water sub-agent", "Hydrological Resource Audits", water_text, water_instruction)
    multi_agent_compiled_pool.update(sub_data)

    # ---------------------------------------------------------------------------------
    # SUB-AGENT 3: AMBIENT AIR NUANCE ROUTINE
    # ---------------------------------------------------------------------------------
    air_text = extract_single_page_text(pdf_source, routing_map["Air Emissions"])
    air_instruction = """
    Extract non-GHG emissions: 'noxkg', 'soxkg', and 'particulatematterpmkg'.
    Return exactly this JSON layout:
    {"noxkg": {"DCYMain": 123, "DPYMain": 123}, ...}
    """
    sub_data = run_specialized_sub_agent("Air Emissions sub-agent", "Atmospheric Pollutant Logs", air_text, air_instruction)
    multi_agent_compiled_pool.update(sub_data)

    # ---------------------------------------------------------------------------------
    # SUB-AGENT 4: CLIMATE GHG CARGO ROUTINE
    # ---------------------------------------------------------------------------------
    ghg_text = extract_single_page_text(pdf_source, routing_map["GHG Emissions"])
    ghg_instruction = """
    Extract greenhouse gases: 'chnohfcspfcssfo' (Scope 1) and 'ghgintocochnohfcspfcssfa' (Scope 2).
    Return exactly this JSON layout:
    {"chnohfcspfcssfo": {"DCYMain": 123, "DPYMain": 123}, ...}
    """
    sub_data = run_specialized_sub_agent("GHG climate sub-agent", "Carbon Accounting Records", ghg_text, ghg_instruction)
    multi_agent_compiled_pool.update(sub_data)

    # ---------------------------------------------------------------------------------
    # SUB-AGENT 5: MATERIAL WASTE LIFE-CYCLE ROUTINE
    # ---------------------------------------------------------------------------------
    waste_text = extract_single_page_text(pdf_source, routing_map["Waste"])
    waste_instruction = """
    Extract waste metrics: 'ualplasticwastea', 'epewasteb', 'biomedicalwastec', 
    'constructionanddemolitionwasted', 'batterywastee', and 'totalabcdefgh'.
    Return exactly this JSON layout:
    {"ualplasticwastea": {"DCYMain": 123, "DPYMain": 123}, ...}
    """
    sub_data = run_specialized_sub_agent("Waste Management sub-agent", "Circular Economy Material Balances", waste_text, waste_instruction)
    multi_agent_compiled_pool.update(sub_data)

    # Save the consolidated multi-agent intelligence payload to disk
    output_agent_json = "Data/output_reports/multi_agent_payload.json"
    os.makedirs(os.path.dirname(output_agent_json), exist_ok=True)
    with open(output_agent_json, "w") as f:
        json.dump(multi_agent_compiled_pool, f, indent=4)
        
    print(f"\n✨ Multi-Agent Context Slicing Run Finished! Saved combined state to: {output_agent_json}")
    return multi_agent_compiled_pool

if __name__ == "__main__":
    execute_agent_framework_pipeline()