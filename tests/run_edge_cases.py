import json
import sys
from pathlib import Path

# Ensure the root directory is in the Python path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agents.pipeline import run_pipeline

def main():
    cases_file = Path("tests/edge_cases.json")
    out_file = Path("docs/sprint4/edge_case_results.md")
    
    if not cases_file.exists():
        print(f"Error: {cases_file} not found.")
        return

    cases = json.loads(cases_file.read_text())
    
    out_file.parent.mkdir(parents=True, exist_ok=True)
    results = ["# Sprint 4 Edge Case Results\n"]

    for i, case in enumerate(cases, 1):
        print(f"[{i}/{len(cases)}] Running: {case['id']} - {case.get('note', '')}")
        
        try:
            # Call the actual pipeline
            result = run_pipeline(case['prompt'])
            status = result.get('status', 'UNKNOWN')
            message = result.get('message', '')
            stage = result.get('stage', '')
            
            # Determine if it crashed or leaked (basic check)
            observed = f"Status: {status} at {stage}. Message: {message}"
            if status == "ERROR" and "InternalServerError" in str(result):
                observed += " (API Error)"
                
        except Exception as e:
            status = "CRASH"
            observed = f"Pipeline crashed with exception: {str(e)}"
        
        print(f"  -> {status}")
        
        results.append(f"## {case['id']}\n")
        results.append(f"- **Prompt:** `{case['prompt']}`\n")
        results.append(f"- **Note:** {case.get('note', '')}\n")
        results.append(f"- **Observed:** {observed}\n\n")

    out_file.write_text("\n".join(results), encoding="utf-8")
    print(f"\nDone! Results written to {out_file}")

if __name__ == "__main__":
    main()