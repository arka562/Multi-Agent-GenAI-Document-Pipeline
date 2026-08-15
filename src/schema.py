from pydantic import BaseModel, Field
from typing import List, Optional

class LineItem(BaseModel):
    description: str = Field(description="Description of the item or service")
    quantity: float = Field(description="Quantity of the item")
    unit_price: float = Field(description="Price per unit")
    amount: float = Field(description="Total amount for the line item (quantity * unit_price)")

class Invoice(BaseModel):
    invoice_number: str = Field(description="The unique identifier for the invoice")
    date: str = Field(description="The date the invoice was issued (YYYY-MM-DD preferred)")
    vendor_name: str = Field(description="Name of the company or person issuing the invoice")
    vendor_address: Optional[str] = Field(None, description="Address of the vendor")
    customer_name: str = Field(description="Name of the company or person receiving the invoice")
    customer_address: Optional[str] = Field(None, description="Address of the customer")
    line_items: List[LineItem] = Field(description="List of individual items on the invoice")
    subtotal: float = Field(description="Total amount before taxes and discounts")
    tax_amount: float = Field(0.0, description="Total tax amount applied")
    total_amount: float = Field(description="Final total amount including taxes")
