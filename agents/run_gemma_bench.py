import os
import json
import re
import time
import pdfplumber
import ollama
from reconcile_engine import dynamic_semantic_page_router

def run_sliced_gemma_bench():
    pdf_source = "Data/incoming_pdfs/infy_principle6.pdf"
    
    if not os.path.exists(pdf_source):
        print(f"❌ Target document missing at: {pdf_source}")
        return
        
    routing_map = dynamic_semantic_page_router(pdf_source)
    
    gemma_master_output = {
        "energy": {}, "water": {}, "air_emissions": {}, "ghg_carbon": {}, "waste": {}
    }
    
    execution_matrix = [
        {"pillar": "energy", "anchor": "Energy", "keys": ["totalelectricityconsumptiong", "totalfuelconsumptiong", "energyintensityperrupeeofover"]},
        {"pillar": "water", "anchor": "Water", "keys": ["isurfacewaterd", "iigroundwaterst", "iiithirdpartywaterna", "totalvolumeofwaterwithdrawaliiiiiiivvor", "totalvolumeofwaterconsumptioninkilolitres"]},
        {"pillar": "air_emissions", "anchor": "Air Emissions", "keys": ["noxkg", "soxkg", "particulatematterpmkg"]},
        {"pillar": "ghg_carbon", "anchor": "GHG Emissions", "keys": ["chnohfcspfcssfa", "ghgintocochnohfcspfcssfa"]},
        {"pillar": "waste", "anchor": "Waste", "keys": ["ualplasticwastea", "epewasteb", "biomedicalwastec", "constructionanddemolitionwasted", "batterywastee", "totalabcdefgh"]}
    ]
    
    print("\n🚀 Initializing Sliced Gemma 4 12B Streaming Chat Channels...")
    start_total_time = time.time()
    
    for idx, module in enumerate(execution_matrix, 1):
        pillar = module["pillar"]
        anchor = module["anchor"]
        target_keys = module["keys"]
        
        target_page_idx = routing_map.get(anchor)
        if target_page_idx is None and pillar == "waste":
            target_page_idx = 4
            
        if target_page_idx is None:
            print(f"\n⚠️ [{idx}/{len(execution_matrix)}] Anchor missing for [{anchor}]. Skipping module.")
            continue
            
        print("\n" + "="*80)
        print(f"📋 MODULE {idx}/{len(execution_matrix)}: Processing [{pillar.upper()}] (PDF Page {target_page_idx + 1})")
        print("="*80)
        
        with pdfplumber.open(pdf_source) as pdf:
            context_slice = pdf.pages[target_page_idx].extract_text()
            
        json_layout = ", ".join([f'"{k}": {{"DCYMain": null, "DPYMain": null}}' for k in target_keys])
        
        seg_start_time = time.time()
        print(f"🎬 [LIVE TOKEN MONITOR - STREAMING CHAT INFERENCE]:\n")
        
        try:
            # Native chat structure with formatting and streaming enabled simultaneously
            response_stream = ollama.chat(
                model='gemma4:12b',
                format='json',
                messages=[
                    {
                        "role": "system",
                        "content": f"You are a strict corporate sustainability auditor. Your task is to extract metrics and return a JSON object matching this schema exactly: {{{json_layout}}}. Output ONLY valid raw JSON. Do not include markdown code fencing or blocks."
                    },
                    {
                        "role": "user",
                        "content": f"EXTRACT METRICS FOR: {', '.join(target_keys)} FROM THIS TEXT:\n\n{context_slice}"
                    }
                ],
                options={'temperature': 0.0},
                stream=True
            )
            
            full_output = ""
            for chunk in response_stream:
                token = chunk.get('message', {}).get('content', '')
                full_output += token
                print(token, end='', flush=True)
            print("\n" + "-"*80)
            
            # Clean up unexpected characters or trailing blocks if any slipped through formatting rules
            clean_str = re.sub(r'```json|```', '', full_output).strip()
            json_match = re.search(r'(\{.*\})', clean_str, re.DOTALL)
            final_json = json_match.group(1) if json_match else clean_str
            
            parsed_pillar_data = json.loads(final_json)
            gemma_master_output[pillar] = parsed_pillar_data
            
            seg_elapsed = time.time() - seg_start_time
            print(f"✅ Module [{pillar.upper()}] completed successfully in {seg_elapsed:.2f} seconds.")
            
        except Exception as seg_err:
            seg_failed_time = time.time() - seg_start_time
            print(f"\n❌ Sliced Segment processing failed for [{pillar}] after {seg_failed_time:.2f}s: {str(seg_err)}")
            gemma_master_output[pillar] = {k: {"DCYMain": "ERR", "DPYMain": "ERR"} for k in target_keys}

    output_path = "Data/output_reports/gemma4_bench_output.json"
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w") as f:
        json.dump(gemma_master_output, f, indent=4)
        
    print("\n" + "="*80)
    print(f"⚡ Total Sliced Chat Benchmark Run Complete in {time.time() - start_total_time:.2f} seconds!")
    print(f"💾 File written successfully to: {output_path}")
    print("="*80 + "\n")

if __name__ == "__main__":
    run_sliced_gemma_bench()