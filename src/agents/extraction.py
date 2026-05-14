import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage
from src.models import InvoiceData
import base64

def extract_invoice_data(file_bytes: bytes, mime_type: str) -> InvoiceData:
    """
    Uses Gemini to extract structured JSON from the invoice image/pdf.
    """
    llm = ChatGoogleGenerativeAI(
        model="gemini-1.5-flash",
        temperature=0.0
    )
    
    # Bind the pydantic model to force structured output
    structured_llm = llm.with_structured_output(InvoiceData)
    
    encoded_file = base64.b64encode(file_bytes).decode('utf-8')
    
    message = HumanMessage(
        content=[
            {
                "type": "text",
                "text": "Extract the invoice details into the requested JSON format. Be precise with the math and numbers."
            },
            {
                "type": "image_url",
                "image_url": {"url": f"data:{mime_type};base64,{encoded_file}"}
            }
        ]
    )
    
    result = structured_llm.invoke([message])
    return result
