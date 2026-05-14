from typing import TypedDict, Optional
from langgraph.graph import StateGraph, END
from src.models import InvoiceData
from src.agents.extraction import extract_invoice_data
from src.agents.validation import validate_invoice
from src.agents.classification import verify_hsn_classification
from src.agents.compliance_rag import check_compliance

class GraphState(TypedDict):
    file_bytes: bytes
    mime_type: str
    invoice_data: Optional[InvoiceData]
    validation_results: Optional[dict]
    classification_results: Optional[dict]
    compliance_report: Optional[str]
    final_report: Optional[str]

def extract_node(state: GraphState):
    print("Running Extraction Agent...")
    invoice_data = extract_invoice_data(state["file_bytes"], state["mime_type"])
    return {"invoice_data": invoice_data}

def validate_node(state: GraphState):
    print("Running Validation Agent...")
    results = validate_invoice(state["invoice_data"])
    return {"validation_results": results}

def classify_node(state: GraphState):
    print("Running Classification Agent...")
    results = verify_hsn_classification(state["invoice_data"])
    return {"classification_results": {"is_valid": results.is_valid, "reasoning": results.reasoning}}

def compliance_node(state: GraphState):
    print("Running Compliance RAG Agent...")
    report = check_compliance(state["invoice_data"])
    return {"compliance_report": report}

def generate_report_node(state: GraphState):
    print("Generating Final Report...")
    # Aggregate all the data into a final markdown string
    report = "## Final GST Compliance Report\n\n"
    
    report += "### 1. Extracted Data Summary\n"
    report += f"- **Invoice No**: {state['invoice_data'].invoice_number}\n"
    report += f"- **Supplier GSTIN**: {state['invoice_data'].supplier_gstin}\n"
    report += f"- **Total Amount**: ₹{state['invoice_data'].total_amount}\n\n"
    
    report += "### 2. Validation Checks\n"
    val_res = state["validation_results"]
    report += f"- **Status**: {'Passed' if val_res['is_valid'] else 'Failed'}\n"
    for issue in val_res["issues"]:
        report += f"  - ❌ {issue}\n"
    report += "\n"
        
    report += "### 3. HSN/SAC Classification\n"
    class_res = state["classification_results"]
    report += f"- **Status**: {'Passed' if class_res['is_valid'] else 'Failed'}\n"
    report += f"- **Reasoning**: {class_res['reasoning']}\n\n"
    
    report += "### 4. RAG Compliance Analysis\n"
    report += f"{state['compliance_report']}\n"
    
    return {"final_report": report}

# Build Graph
workflow = StateGraph(GraphState)

workflow.add_node("extract", extract_node)
workflow.add_node("validate", validate_node)
workflow.add_node("classify", classify_node)
workflow.add_node("compliance", compliance_node)
workflow.add_node("report", generate_report_node)

workflow.set_entry_point("extract")
workflow.add_edge("extract", "validate")
workflow.add_edge("validate", "classify")
workflow.add_edge("classify", "compliance")
workflow.add_edge("compliance", "report")
workflow.add_edge("report", END)

app = workflow.compile()

def run_workflow(file_bytes: bytes, mime_type: str):
    inputs = {"file_bytes": file_bytes, "mime_type": mime_type}
    return app.invoke(inputs)
