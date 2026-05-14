# AI-Powered GST Compliance & Invoice Validation Agent

Built a multi-agent Generative AI system that automates GST invoice validation, tax classification, and compliance checking using RAG and LLMs.

## 🚀 Features
- **Intelligent Invoice Extraction:** Extracts structured data from invoice PDFs/images using OCR and Gemini.
- **GSTIN Validation:** Validates GSTIN format and structure.
- **Tax Mismatch Detection:** Mathematically checks and flags mismatches between base amounts, tax rates, and tax amounts.
- **HSN/SAC Tax Classification:** Uses an AI classification agent to verify if HSN/SAC codes match line item descriptions.
- **RAG-based Compliance Checking:** Retrieves GST rules from a vector database (ChromaDB) to provide context-aware compliance checks against Indian tax regulations.
- **Compliance Report Generator:** A dedicated agent synthesizes all findings into a professional, actionable Markdown report.

## 🛠 Tech Stack
- **Python**
- **LangChain & LangGraph**
- **Google Gemini (LLM & Vision)**
- **ChromaDB**
- **Streamlit**
- **Pandas & Pydantic**

## 💻 How to Run Locally

1. **Clone the repository:**
   ```bash
   git clone <your-repo-url>
   cd <your-repo-name>
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the Streamlit Application:**
   ```bash
   python -m streamlit run app.py
   ```

4. **Run the CLI Test Script (Optional):**
   You can also test the deterministic and LLM logic sequentially using the test script. Ensure your `GOOGLE_API_KEY` is set in your environment variables.
   ```bash
   python test_agents.py
   ```

## 🏗 System Architecture (Multi-Agent Workflow)
1. **Extraction Agent:** Processes the uploaded invoice (PDF/Image).
2. **Validation Agent:** Deterministic mathematical validation of tax calculations.
3. **Classification Agent:** AI verification of product tax codes.
4. **Compliance RAG Agent:** Semantic search against real GST rules.
5. **Report Generator:** Synthesizes the results into a structured output.
