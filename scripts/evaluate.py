import json
import os
import time
from typing import Dict, Any

# Ensure we can import from src, and that src/pipeline.py can import schema
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(os.path.join(os.path.dirname(__file__), "..", "src"))

from src.pipeline import process_document

def evaluate_pipeline():
    data_path = os.path.join(os.path.dirname(__file__), "..", "data", "synthetic_invoices.json")
    if not os.path.exists(data_path):
        print("Data file not found. Generate it first.")
        return

    with open(data_path, "r") as f:
        invoices = json.load(f)

    total_invoices = len(invoices)
    success_count = 0
    handoff_failures = 0
    start_time = time.time()

    print(f"Starting evaluation of {total_invoices} invoices...\n")

    for i, invoice in enumerate(invoices):
        print(f"[{i+1}/{total_invoices}] Processing {invoice['id']}...")
        
        try:
            # Process through LangGraph pipeline
            result = process_document(invoice["raw_text"])
            
            # Check for validation errors (indicating a handoff/extraction failure)
            if result.get("validation_errors"):
                handoff_failures += 1
                print(f"  -> Handoff/Validation Failure: {result['validation_errors']}")
            else:
                success_count += 1
                print("  -> Success")
                
        except Exception as e:
            print(f"  -> Pipeline Exception: {e}")

    end_time = time.time()
    total_time = end_time - start_time
    avg_latency = total_time / total_invoices if total_invoices > 0 else 0

    print("\n" + "="*40)
    print("EVALUATION RESULTS")
    print("="*40)
    print(f"Total Documents Processed : {total_invoices}")
    print(f"Successful Extractions    : {success_count} ({success_count/total_invoices*100:.1f}%)")
    print(f"Handoff/Validation Errors : {handoff_failures} ({handoff_failures/total_invoices*100:.1f}%)")
    print(f"Total Time                : {total_time:.2f} seconds")
    print(f"Average Latency / Doc     : {avg_latency:.2f} seconds")
    print("="*40)

if __name__ == "__main__":
    evaluate_pipeline()
