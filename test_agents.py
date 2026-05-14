import os
from src.models import InvoiceData, LineItem
from src.agents.validation import validate_invoice
from src.agents.classification import verify_hsn_classification
from src.agents.compliance_rag import check_compliance
from src.graph import generate_report_node, GraphState

def test_compliance_report_generator():
    print("--- Starting Compliance Report Generator Test ---")
    
    # 1. Mock Extracted Data
    mock_invoice = InvoiceData(
        invoice_number="INV-2024-001",
        invoice_date="2024-03-01",
        supplier_gstin="27AADCB2230M1Z2", # 27 = Maharashtra
        buyer_gstin="27ABCDE1234F1Z5", # 27 = Maharashtra, should be intra-state
        line_items=[
            LineItem(
                description="Laptop",
                hsn_sac="8471",
                quantity=1.0,
                unit_price=50000.0,
                base_amount=50000.0,
                tax_rate=18.0,
                tax_amount=9000.0
            )
        ],
        total_base_amount=50000.0,
        total_tax_amount=9000.0,
        total_amount=59000.0,
        cgst_amount=4500.0,
        sgst_amount=4500.0,
        igst_amount=0.0
    )
    
    # Check if GOOGLE_API_KEY is set for the LLM agents
    if not os.environ.get("GOOGLE_API_KEY"):
        print("\nWARNING: GOOGLE_API_KEY environment variable is not set.")
        print("Please set it to test the LLM agents (Classification & RAG).")
        print("Skipping full LLM test...\n")
        
        # Test just the deterministic validation
        val_res = validate_invoice(mock_invoice)
        print("Validation Result (Without LLMs):", val_res)
        return

    # 2. Run Validation
    print("Running Validation Agent...")
    val_res = validate_invoice(mock_invoice)
    
    # 3. Run Classification
    print("Running Classification Agent...")
    class_res = verify_hsn_classification(mock_invoice)
    class_res_dict = {"is_valid": class_res.is_valid, "reasoning": class_res.reasoning}
    
    # 4. Run RAG Compliance
    print("Running Compliance RAG Agent...")
    comp_report = check_compliance(mock_invoice)
    
    # 5. Generate Final Report
    print("Generating Final Compliance Report...\n")
    state = GraphState(
        file_bytes=b"",
        mime_type="",
        invoice_data=mock_invoice,
        validation_results=val_res,
        classification_results=class_res_dict,
        compliance_report=comp_report,
        final_report=None
    )
    
    final_state = generate_report_node(state)
    print("==================================================")
    print(final_state["final_report"])
    print("==================================================")
    
if __name__ == "__main__":
    test_compliance_report_generator()
