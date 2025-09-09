"""
Document Controller - Stub implementation
"""
import logging
from config.settings import INVOICE_PREFIX, RECEIPT_PREFIX, INVOICE_START_NUMBER, RECEIPT_START_NUMBER

logger = logging.getLogger(__name__)

# Global counters (in production, these should be in database)
_invoice_counter = INVOICE_START_NUMBER
_receipt_counter = RECEIPT_START_NUMBER

def get_next_invoice_number():
    """Get next invoice number"""
    global _invoice_counter
    number = f"{INVOICE_PREFIX}-{_invoice_counter:06d}"
    _invoice_counter += 1
    return number

def get_next_receipt_number():
    """Get next receipt number"""
    global _receipt_counter
    number = f"{RECEIPT_PREFIX}-{_receipt_counter:06d}"
    _receipt_counter += 1
    return number
