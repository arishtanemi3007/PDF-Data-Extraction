import subprocess
import os

def run_all():
    # Indicators and their folder paths
    indicators = ["water", "air", "ghg", "waste"]
    
    print("🚀 Starting ESG Pipeline...")
    
    for ind in indicators:
        print(f"\n--- Processing: {ind.upper()} ---")
        
        # Run Agent
        agent_cmd = ["python", f"agents/agent_gemma_{ind}.py"]
        subprocess.run(agent_cmd)
        
        # Run Exporter
        export_cmd = ["python", f"exporters/export_gemma_{ind}.py"]
        subprocess.run(export_cmd)
        
    print("\n✅ Pipeline Complete. Reports generated in Data/output_reports/")

if __name__ == "__main__":
    run_all()