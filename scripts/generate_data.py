import json
import random
import os
from faker import Faker
from datetime import timedelta

fake = Faker()

def generate_invoice_data(num_invoices=30):
    invoices = []
    
    for i in range(num_invoices):
        vendor_name = fake.company()
        vendor_address = fake.address().replace('\n', ', ')
        customer_name = fake.company()
        customer_address = fake.address().replace('\n', ', ')
        
        date = fake.date_this_year()
        invoice_number = f"INV-{fake.unique.random_int(min=10000, max=99999)}"
        
        num_items = random.randint(1, 5)
        line_items = []
        subtotal = 0.0
        
        for _ in range(num_items):
            desc = fake.catch_phrase()
            qty = random.randint(1, 10)
            price = round(random.uniform(10.0, 500.0), 2)
            amount = round(qty * price, 2)
            subtotal += amount
            
            line_items.append({
                "description": desc,
                "quantity": qty,
                "unit_price": price,
                "amount": amount
            })
            
        subtotal = round(subtotal, 2)
        tax_rate = random.choice([0.0, 0.05, 0.08, 0.10])
        tax_amount = round(subtotal * tax_rate, 2)
        total_amount = round(subtotal + tax_amount, 2)
        
        # Generate unstructured text format
        text = f"""
INVOICE
--------------------------------------------------
From: {vendor_name}
{vendor_address}

To: {customer_name}
{customer_address}

Invoice No: {invoice_number}
Date: {date.strftime('%Y-%m-%d')}
--------------------------------------------------
Items:
"""
        for item in line_items:
            text += f"- {item['quantity']}x {item['description']} @ ${item['unit_price']:.2f} = ${item['amount']:.2f}\n"
            
        text += f"""--------------------------------------------------
Subtotal: ${subtotal:.2f}
Tax ({tax_rate*100}%): ${tax_amount:.2f}
TOTAL: ${total_amount:.2f}
"""
        
        invoices.append({
            "id": invoice_number,
            "raw_text": text,
            "ground_truth": {
                "invoice_number": invoice_number,
                "date": date.strftime('%Y-%m-%d'),
                "vendor_name": vendor_name,
                "vendor_address": vendor_address,
                "customer_name": customer_name,
                "customer_address": customer_address,
                "line_items": line_items,
                "subtotal": subtotal,
                "tax_amount": tax_amount,
                "total_amount": total_amount
            }
        })
        
    return invoices

if __name__ == "__main__":
    os.makedirs("data", exist_ok=True)
    data = generate_invoice_data(30)
    
    with open("data/synthetic_invoices.json", "w") as f:
        json.dump(data, f, indent=2)
        
    print(f"Generated 30 synthetic invoices in data/synthetic_invoices.json")
