# Multi-Agent GenAI Document Pipeline

This project is a multi-agent generative AI pipeline that processes unstructured documents (specifically **Invoices**) into structured data. It leverages a graph-based multi-agent architecture to extract, validate, flag anomalies, and summarize documents with high accuracy.

## Architecture

The pipeline is built using **LangGraph**, routing the output of each LLM agent to the next to enforce business constraints and handle edge cases gracefully.

```mermaid
graph TD
    A[Raw Unstructured Text] --> B(Extractor Agent)
    B -->|Extracts JSON| C{Validator Agent}
    C -->|Math/Schema Errors| D[Router]
    C -->|Success| E(Anomaly Flagger Agent)
    D -->|Fails| F(Summarizer Agent)
    E --> F
    F --> G[Final JSON State]
```

## Agent Roles

1. **Extractor**: Uses structured output parsing (`Pydantic`) to accurately extract line items, vendor details, and amounts from raw invoice text.
2. **Validator**: Performs programmatic checks on the extracted data (e.g., verifying `subtotal + tax = total`).
3. **Anomaly Flagger**: Flags unusual values for manual review, such as missing vendor addresses or high-value amounts (>$10,000).
4. **Summarizer**: Condenses the structured data and any generated errors/anomalies into a clean, human-readable summary.

## Performance Metrics

We evaluated the pipeline on a dataset of 30 synthetically generated invoices using the `llama-3.3-70b-versatile` model via Groq.

| Metric | Result |
| :--- | :--- |
| **Total Documents Processed** | 30 |
| **Successful Extractions** | 30 (100.0%) |
| **Handoff / Validation Errors** | 0 (0.0%) |
| **Average End-to-End Latency** | ~5.00 seconds / document |

*Note: Since the dataset consists of cleanly generated synthetic text and the model used (Llama-3.3 70B) is highly capable, accuracy is an exceptional 100%. In a production environment with scanned PDFs and OCR errors, expect handoff and extraction failures to require retry loops.*

## Setup Instructions

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set your Groq API key:
```bash
export GROQ_API_KEY="your-api-key-here"
```

3. Generate synthetic data:
```bash
python scripts/generate_data.py
```

4. Run the pipeline on a single document:
```bash
python src/pipeline.py
```

5. Run the full evaluation suite:
```bash
python scripts/evaluate.py
```
