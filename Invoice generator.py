"""
PROJECT 3 - INVOICE GENERATOR
Tools: Python
Features: Generate bill based on input, business logic
"""

import os
import json
from datetime import datetime, timedelta

INVOICES_FILE = "invoices.json"

def load_invoices():
    if os.path.exists(INVOICES_FILE):
        with open(INVOICES_FILE, "r") as f:
            return json.load(f)
    return []

def save_invoices(invoices):
    with open(INVOICES_FILE, "w") as f:
        json.dump(invoices, f, indent=4)

def get_invoice_number(invoices):
    if not invoices:
        return "INV-0001"
    last_num = int(invoices[-1]["invoice_no"].split("-")[1])
    return f"INV-{last_num + 1:04d}"

def get_client_info():
    print("\n--- CLIENT INFORMATION ---")
    name    = input("Client Name   : ").strip()
    email   = input("Client Email  : ").strip()
    phone   = input("Client Phone  : ").strip()
    address = input("Client Address: ").strip()
    return {"name": name, "email": email, "phone": phone, "address": address}

def get_company_info():
    print("\n--- YOUR COMPANY INFORMATION ---")
    name    = input("Company Name   : ").strip()
    email   = input("Company Email  : ").strip()
    phone   = input("Company Phone  : ").strip()
    address = input("Company Address: ").strip()
    return {"name": name, "email": email, "phone": phone, "address": address}

def get_items():
    items = []
    print("\n--- ADD ITEMS/SERVICES ---")
    print("(Type 'done' when finished)\n")
    while True:
        desc = input("Item/Service description (or 'done'): ").strip()
        if desc.lower() == "done":
            if not items:
                print("Please add at least one item.")
                continue
            break
        while True:
            try:
                qty = float(input(f"  Quantity for '{desc}': "))
                if qty <= 0:
                    print("  Quantity must be positive.")
                    continue
                break
            except ValueError:
                print("  Invalid quantity.")
        while True:
            try:
                price = float(input(f"  Unit Price (PKR) for '{desc}': "))
                if price < 0:
                    print("  Price cannot be negative.")
                    continue
                break
            except ValueError:
                print("  Invalid price.")
        subtotal = qty * price
        items.append({"description": desc, "quantity": qty, "unit_price": price, "subtotal": subtotal})
        print(f"  ✅ Added: {qty} x PKR {price:.2f} = PKR {subtotal:.2f}\n")
    return items

def calculate_totals(items, tax_rate=0.0, discount=0.0):
    subtotal   = sum(item["subtotal"] for item in items)
    disc_amt   = subtotal * (discount / 100)
    after_disc = subtotal - disc_amt
    tax_amt    = after_disc * (tax_rate / 100)
    grand_total = after_disc + tax_amt
    return {
        "subtotal": subtotal,
        "discount_pct": discount,
        "discount_amt": disc_amt,
        "tax_pct": tax_rate,
        "tax_amt": tax_amt,
        "grand_total": grand_total
    }

def print_invoice(invoice):
    w = 60
    line = "=" * w
    thin = "-" * w
    print("\n" + line)
    print(f"{'INVOICE':^{w}}")
    print(line)
    print(f"  Company  : {invoice['company']['name']}")
    print(f"  Email    : {invoice['company']['email']}")
    print(f"  Phone    : {invoice['company']['phone']}")
    print(f"  Address  : {invoice['company']['address']}")
    print(thin)
    print(f"  Invoice No : {invoice['invoice_no']}")
    print(f"  Date       : {invoice['date']}")
    print(f"  Due Date   : {invoice['due_date']}")
    print(thin)
    print(f"  Bill To  : {invoice['client']['name']}")
    print(f"  Email    : {invoice['client']['email']}")
    print(f"  Phone    : {invoice['client']['phone']}")
    print(f"  Address  : {invoice['client']['address']}")
    print(thin)
    print(f"  {'DESCRIPTION':<28} {'QTY':>5} {'PRICE':>10} {'TOTAL':>10}")
    print(thin)
    for item in invoice["items"]:
        print(f"  {item['description']:<28} {item['quantity']:>5.1f} {item['unit_price']:>10.2f} {item['subtotal']:>10.2f}")
    print(thin)
    totals = invoice["totals"]
    print(f"  {'Subtotal':<40} PKR {totals['subtotal']:>10.2f}")
    if totals["discount_pct"] > 0:
        print(f"  {'Discount (' + str(totals['discount_pct']) + '%)':<40} PKR -{totals['discount_amt']:>9.2f}")
    if totals["tax_pct"] > 0:
        print(f"  {'Tax (' + str(totals['tax_pct']) + '%)':<40} PKR {totals['tax_amt']:>10.2f}")
    print(thin)
    print(f"  {'GRAND TOTAL':<40} PKR {totals['grand_total']:>10.2f}")
    print(line)
    print(f"  Status   : {invoice['status'].upper()}")
    print(f"  Notes    : {invoice.get('notes', 'N/A')}")
    print(line + "\n")

def create_invoice(invoices):
    print("\n=== CREATE NEW INVOICE ===")
    company = get_company_info()
    client  = get_client_info()
    items   = get_items()
    try:
        discount = float(input("\nDiscount % (0 if none): ") or 0)
    except ValueError:
        discount = 0.0
    try:
        tax = float(input("Tax/GST % (0 if none): ") or 0)
    except ValueError:
        tax = 0.0
    notes  = input("Notes/Payment terms (optional): ").strip()
    totals = calculate_totals(items, tax_rate=tax, discount=discount)
    today  = datetime.now()
    invoice = {
        "invoice_no": get_invoice_number(invoices),
        "date":       today.strftime("%Y-%m-%d"),
        "due_date":   (today + timedelta(days=30)).strftime("%Y-%m-%d"),
        "company":    company,
        "client":     client,
        "items":      items,
        "totals":     totals,
        "status":     "unpaid",
        "notes":      notes
    }
    print_invoice(invoice)
    if input("Save this invoice? (y/n): ").strip().lower() == "y":
        invoices.append(invoice)
        save_invoices(invoices)
        print(f"✅ Invoice {invoice['invoice_no']} saved!")

def view_invoices(invoices):
    print("\n--- ALL INVOICES ---")
    if not invoices:
        print("No invoices yet.")
        return
    print(f"{'No.':<12} {'Date':<13} {'Client':<20} {'Total (PKR)':>12} {'Status'}")
    print("-" * 65)
    for inv in invoices:
        print(f"{inv['invoice_no']:<12} {inv['date']:<13} {inv['client']['name']:<20} {inv['totals']['grand_total']:>12.2f}  {inv['status'].upper()}")

def mark_paid(invoices):
    view_invoices(invoices)
    if not invoices:
        return
    inv_no = input("\nEnter Invoice No to mark as PAID: ").strip().upper()
    for inv in invoices:
        if inv["invoice_no"] == inv_no:
            inv["status"] = "paid"
            save_invoices(invoices)
            print(f"✅ {inv_no} marked as PAID.")
            return
    print("Invoice not found.")

def main():
    print("=" * 45)
    print("   🧾 INVOICE GENERATOR - SoftGrowTech Internship")
    print("=" * 45)
    invoices = load_invoices()
    while True:
        print("\n📌 MENU")
        print("1. Create New Invoice")
        print("2. View All Invoices")
        print("3. Mark Invoice as Paid")
        print("4. Exit")
        choice = input("\nEnter choice (1-4): ").strip()
        if choice == "1":
            create_invoice(invoices)
        elif choice == "2":
            view_invoices(invoices)
        elif choice == "3":
            mark_paid(invoices)
        elif choice == "4":
            print("\nGoodbye! 👋")
            break
        else:
            print("Invalid choice. Try again.")

if __name__ == "__main__":
    main()