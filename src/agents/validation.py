import re
from src.models import InvoiceData

def validate_gstin_format(gstin: str) -> bool:
    if not gstin:
        return False
    # Simplified regex for GSTIN
    pattern = r"^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}$"
    return bool(re.match(pattern, gstin))

def validate_invoice(invoice: InvoiceData) -> dict:
    """
    Performs mathematical and rule-based validation on the invoice.
    """
    issues = []
    
    # 1. Validate GSTIN format
    if not validate_gstin_format(invoice.supplier_gstin):
        issues.append("Supplier GSTIN format is invalid.")
    
    if invoice.buyer_gstin and not validate_gstin_format(invoice.buyer_gstin):
        issues.append("Buyer GSTIN format is invalid.")
        
    # 2. State Code Check
    supplier_state = invoice.supplier_gstin[:2] if invoice.supplier_gstin else None
    buyer_state = invoice.buyer_gstin[:2] if invoice.buyer_gstin else None
    
    is_interstate = supplier_state != buyer_state if buyer_state else False
    
    # 3. Line Item Math Verification
    calculated_total_base = 0
    calculated_total_tax = 0
    
    for idx, item in enumerate(invoice.line_items):
        calculated_tax = round(item.base_amount * (item.tax_rate / 100), 2)
        if abs(calculated_tax - item.tax_amount) > 1.0: # Tolerance for rounding
            issues.append(f"Line {idx+1}: Tax amount mismatch. Expected ~{calculated_tax}, Found {item.tax_amount}")
        
        calculated_total_base += item.base_amount
        calculated_total_tax += item.tax_amount
        
    # 4. Total Math Verification
    if abs(calculated_total_base - invoice.total_base_amount) > 1.0:
        issues.append(f"Total base amount mismatch. Sum of line items: {calculated_total_base}, Stated: {invoice.total_base_amount}")
        
    if abs(calculated_total_tax - invoice.total_tax_amount) > 1.0:
        issues.append(f"Total tax amount mismatch. Sum of line items: {calculated_total_tax}, Stated: {invoice.total_tax_amount}")
        
    total_expected = invoice.total_base_amount + invoice.total_tax_amount
    if abs(total_expected - invoice.total_amount) > 1.0:
        issues.append(f"Total amount mismatch. Expected (Base+Tax): {total_expected}, Stated: {invoice.total_amount}")
        
    # 5. CGST/SGST vs IGST Verification
    if buyer_state:
        has_cgst_sgst = (invoice.cgst_amount or 0) > 0 and (invoice.sgst_amount or 0) > 0
        has_igst = (invoice.igst_amount or 0) > 0
        
        if is_interstate and has_cgst_sgst:
            issues.append("Inter-state transaction (Supplier and Buyer in different states) should apply IGST, not CGST/SGST.")
        elif not is_interstate and has_igst:
            issues.append("Intra-state transaction (Supplier and Buyer in same state) should apply CGST/SGST, not IGST.")
            
    return {
        "is_valid": len(issues) == 0,
        "issues": issues
    }
