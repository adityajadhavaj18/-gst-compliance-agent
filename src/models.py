from pydantic import BaseModel, Field
from typing import List, Optional

class LineItem(BaseModel):
    description: str = Field(description="Description of the item or service")
    hsn_sac: str = Field(description="HSN or SAC code of the item")
    quantity: float = Field(description="Quantity of the item")
    unit_price: float = Field(description="Price per unit")
    base_amount: float = Field(description="Total base amount before tax")
    tax_rate: float = Field(description="Total tax rate applied (e.g., 18 for 18%)")
    tax_amount: float = Field(description="Total tax amount for this item")

class InvoiceData(BaseModel):
    invoice_number: str = Field(description="The unique invoice number")
    invoice_date: str = Field(description="The date of the invoice")
    supplier_gstin: str = Field(description="GSTIN of the supplier (seller)")
    buyer_gstin: Optional[str] = Field(None, description="GSTIN of the buyer (if present)")
    line_items: List[LineItem] = Field(description="List of items in the invoice")
    total_base_amount: float = Field(description="Total base amount of the invoice")
    total_tax_amount: float = Field(description="Total tax amount of the invoice")
    total_amount: float = Field(description="Total amount including tax")
    cgst_amount: Optional[float] = Field(None, description="Total CGST amount")
    sgst_amount: Optional[float] = Field(None, description="Total SGST amount")
    igst_amount: Optional[float] = Field(None, description="Total IGST amount")
