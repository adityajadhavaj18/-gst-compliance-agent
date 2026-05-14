from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage
from src.models import InvoiceData
from pydantic import BaseModel, Field

class HSNValidationResult(BaseModel):
    is_valid: bool = Field(description="True if the HSN/SAC codes match the descriptions, False otherwise")
    reasoning: str = Field(description="Explanation of any mismatches found")

def verify_hsn_classification(invoice: InvoiceData) -> HSNValidationResult:
    """
    Uses LLM to verify if the HSN/SAC codes roughly match the line item descriptions.
    """
    if not invoice.line_items:
        return HSNValidationResult(is_valid=True, reasoning="No line items to check.")
        
    llm = ChatGoogleGenerativeAI(
        model="gemini-1.5-flash",
        temperature=0.0
    )
    
    structured_llm = llm.with_structured_output(HSNValidationResult)
    
    items_str = "\n".join([f"- Description: {item.description}, HSN/SAC: {item.hsn_sac}" for item in invoice.line_items])
    
    prompt = f"""
    You are an expert Indian GST tax consultant.
    Please verify if the following HSN/SAC codes match their respective item descriptions.
    It does not have to be an exact exact match, but broadly correct. If something is completely wrong (e.g. Laptop has HSN for Food), flag it.
    
    Items:
    {items_str}
    
    Return whether the classification looks valid, and provide reasoning if not.
    """
    
    message = HumanMessage(content=prompt)
    result = structured_llm.invoke([message])
    return result
