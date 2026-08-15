import json
import os
from typing import Dict, TypedDict, Any
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from langgraph.graph import StateGraph, END
from pydantic import ValidationError
from schema import Invoice

load_dotenv()

# Define the State for the LangGraph
class PipelineState(TypedDict):
    invoice_text: str
    extracted_data: Dict[str, Any]
    validation_errors: list[str]
    anomalies: list[str]
    summary: str
    extraction_retries: int

def get_llm():
    return ChatGroq(model="llama-3.3-70b-versatile", temperature=0)

def extractor_node(state: PipelineState):
    """Extracts JSON from unstructured text."""
    llm = get_llm()
    prompt = PromptTemplate.from_template(
        "Extract invoice details into JSON format.\nText:\n{text}"
    )
    
    # In a real scenario, use with_structured_output(Invoice)
    structured_llm = llm.with_structured_output(Invoice)
    chain = prompt | structured_llm
    
    try:
        result = chain.invoke({"text": state["invoice_text"]})
        # Convert pydantic model to dict
        return {"extracted_data": result.model_dump(), "validation_errors": []}
    except Exception as e:
        return {"extracted_data": {}, "validation_errors": [f"Extraction failed: {str(e)}"]}

def validator_node(state: PipelineState):
    """Validates the extracted data (e.g. math checks)."""
    data = state.get("extracted_data", {})
    errors = state.get("validation_errors", [])
    
    if not data:
        errors.append("No data to validate.")
        return {"validation_errors": errors}
        
    try:
        # Pydantic validation (should already be done by with_structured_output, but good double check)
        invoice = Invoice(**data)
        
        # Business logic validation: subtotal + tax = total
        calc_total = round(invoice.subtotal + invoice.tax_amount, 2)
        if abs(calc_total - invoice.total_amount) > 0.01:
            errors.append(f"Math Error: Subtotal ({invoice.subtotal}) + Tax ({invoice.tax_amount}) != Total ({invoice.total_amount})")
            
    except ValidationError as e:
        errors.append(f"Schema Error: {str(e)}")
        
    return {"validation_errors": errors}

def anomaly_flagger_node(state: PipelineState):
    """Flags anomalies (e.g., missing fields, high amounts)."""
    data = state.get("extracted_data", {})
    anomalies = state.get("anomalies", [])
    
    if not data:
        return {"anomalies": ["No data to analyze."]}
        
    if not data.get("vendor_address"):
        anomalies.append("Missing Vendor Address.")
        
    total = data.get("total_amount", 0.0)
    if total > 10000:
        anomalies.append("High value invoice (> $10,000). Needs manual review.")
        
    return {"anomalies": anomalies}

def summarizer_node(state: PipelineState):
    """Summarizes the invoice processing."""
    data = state.get("extracted_data", {})
    errors = state.get("validation_errors", [])
    anomalies = state.get("anomalies", [])
    
    llm = get_llm()
    prompt = PromptTemplate.from_template(
        """Summarize this invoice. 
        
        Data: {data}
        Errors: {errors}
        Anomalies: {anomalies}
        
        Write a short 2 sentence summary."""
    )
    
    chain = prompt | llm
    result = chain.invoke({
        "data": json.dumps(data),
        "errors": json.dumps(errors),
        "anomalies": json.dumps(anomalies)
    })
    
    return {"summary": result.content}

def router_after_validation(state: PipelineState):
    """Route based on validation errors."""
    if state.get("validation_errors"):
        # For simplicity, if there are errors, we just end.
        # In a robust system, we would route back to extractor for a retry.
        return "summarizer" 
    return "anomaly_flagger"

def build_graph():
    workflow = StateGraph(PipelineState)
    
    workflow.add_node("extractor", extractor_node)
    workflow.add_node("validator", validator_node)
    workflow.add_node("anomaly_flagger", anomaly_flagger_node)
    workflow.add_node("summarizer", summarizer_node)
    
    workflow.set_entry_point("extractor")
    workflow.add_edge("extractor", "validator")
    
    workflow.add_conditional_edges(
        "validator",
        router_after_validation,
        {
            "anomaly_flagger": "anomaly_flagger",
            "summarizer": "summarizer"
        }
    )
    
    workflow.add_edge("anomaly_flagger", "summarizer")
    workflow.add_edge("summarizer", END)
    
    return workflow.compile()

def process_document(text: str):
    app = build_graph()
    initial_state = {
        "invoice_text": text,
        "extracted_data": {},
        "validation_errors": [],
        "anomalies": [],
        "summary": "",
        "extraction_retries": 0
    }
    
    print("--- Starting Pipeline ---")
    final_state = app.invoke(initial_state)
    return final_state

if __name__ == "__main__":
    data_path = os.path.join(os.path.dirname(__file__), "..", "data", "synthetic_invoices.json")
    with open(data_path, "r") as f:
        invoices = json.load(f)
        
    sample = invoices[0]
    result = process_document(sample['raw_text'])
    
    print("\n--- FINAL PIPELINE STATE ---")
    print(json.dumps(result, indent=2))
