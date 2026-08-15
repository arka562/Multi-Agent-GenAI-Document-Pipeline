import json
import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from pydantic import ValidationError
from schema import Invoice

# Load environment variables (e.g., GROQ_API_KEY)
load_dotenv()

def process_invoice(text: str, llm):
    """Process a single invoice text and extract structured data using LLM."""
    
    prompt_template = PromptTemplate(
        template="""You are an expert data extraction assistant. 
Extract the invoice details from the following text and format them according to the provided JSON schema.
Ensure all amounts are numbers, and dates are in YYYY-MM-DD format.

Invoice Text:
{text}
""",
        input_variables=["text"]
    )
    
    # We use with_structured_output to enforce the Pydantic schema
    structured_llm = llm.with_structured_output(Invoice)
    
    chain = prompt_template | structured_llm
    
    print("Extracting data...")
    result = chain.invoke({"text": text})
    return result

def main():
    # Initialize Groq LLM (Ensure GROQ_API_KEY is in your .env or environment variables)
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        print("Error: GROQ_API_KEY not found in environment variables.")
        print("Please set it in a .env file or export it.")
        return

    # Recommended model for structured data tasks on Groq
    llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0)
    
    data_path = os.path.join(os.path.dirname(__file__), "..", "data", "synthetic_invoices.json")
    if not os.path.exists(data_path):
        print(f"Error: Data file not found at {data_path}")
        print("Run 'python scripts/generate_data.py' first.")
        return
        
    with open(data_path, "r") as f:
        invoices = json.load(f)
        
    if not invoices:
        print("No invoices found in the dataset.")
        return
        
    # Test on the first invoice
    sample = invoices[0]
    print(f"Processing invoice ID: {sample['id']}\n")
    print("--- RAW TEXT ---")
    print(sample['raw_text'])
    print("----------------\n")
    
    try:
        extracted_data = process_invoice(sample['raw_text'], llm)
        print("\n--- EXTRACTED DATA ---")
        print(extracted_data.model_dump_json(indent=2))
        print("----------------------")
        print("\nSuccessfully parsed and validated against schema!")
    except Exception as e:
        print(f"\nExtraction failed: {e}")

if __name__ == "__main__":
    main()
