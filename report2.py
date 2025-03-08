from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from num2words import num2words

def generate_invoice(filename, invoice_details, items, tax_details):
    width, height = letter  # Page size
    pdf = canvas.Canvas(filename, pagesize=letter)

    # Set Background Color (Light Pink)
    pdf.setFillColor(colors.HexColor("#FFC0CB"))
    pdf.rect(0, 0, width, height, fill=1, stroke=0)

    # Draw Border
    margin = 20
    pdf.setStrokeColor(colors.black)
    pdf.setLineWidth(2)
    pdf.rect(margin, margin, width - 2 * margin, height - 2 * margin, stroke=1, fill=0)

    # Set text color to black
    pdf.setFillColor(colors.black)

    # Draw "ESTIMATE" at the center above the border
    pdf.setFont("Helvetica-Bold", 16)
    text_width = pdf.stringWidth("ESTIMATE", "Helvetica-Bold", 16)
    pdf.drawString((width - text_width) / 2, height - 10, "ESTIMATE")

    # Header details
    pdf.setFont("Helvetica", 10)
    pdf.drawString(50, 750, f"TO: {invoice_details['customer']}")
    pdf.drawString(50, 735, f"State: {invoice_details['state']}")
    pdf.drawString(400, 750, f"ESTIMATE NO: {invoice_details['number']}")
    pdf.drawString(400, 735, f"DATED: {invoice_details['date']}")

    # Table headers
    y_pos = 690
    pdf.setFont("Helvetica-Bold", 10)
    headers = ["PARTICULARS", "HSN | PACK", "QTY | FREE", "RATE", "AMOUNT"]
    x_positions = [50, 200, 300, 380, 450]

    for i, header in enumerate(headers):
        pdf.drawString(x_positions[i], y_pos, header)

    # Table Items
    pdf.setFont("Helvetica", 10)
    y_pos -= 20  # Move down for the first row

    for item in items:
        pdf.drawString(50, y_pos, item["name"])
        pdf.drawString(200, y_pos, f"{item['hsn']} | {item['pack']}")
        pdf.drawString(300, y_pos, f"{item['qty']} | {item['free']}")
        pdf.drawString(380, y_pos, str(item["rate"]))
        pdf.drawString(450, y_pos, str(item["amount"]))
        y_pos -= 20  # Move down for the next row

    # Summary
    y_pos -= 20
    pdf.setFont("Helvetica", 10)
    pdf.drawString(50, y_pos, f"SUB TOTAL: {tax_details['subtotal']}")
    y_pos -= 15
    pdf.drawString(50, y_pos, f"DISCOUNT: {tax_details['discount']}")
    y_pos -= 15
    pdf.drawString(50, y_pos, f"SGST: {tax_details['sgst']}")
    y_pos -= 15
    pdf.drawString(50, y_pos, f"CGST: {tax_details['cgst']}")

    y_pos -= 25
    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(50, y_pos, f"TOTAL: {tax_details['total']}")
    y_pos -= 20
    pdf.drawString(50, y_pos, f"Rs. {tax_details['amount_words']}")

    # Save the PDF
    pdf.save()
    print(f"Invoice saved as {filename}")


# Example Inputs
invoice_details = {
    "number": "IL-09801",
    "date": "09-12-2024",
    "customer": "M/S CASH SALE",
    "state": "09"
}

items = [
    {"name": "OXUM SPRAY", "hsn": "3004", "pack": "100ML", "qty": 10, "free": 0, "rate": 228.5, "amount": 2285.70},
    {"name": "HAND SANITIZER", "hsn": "3004", "pack": "500ML", "qty": 5, "free": 1, "rate": 150.0, "amount": 750.00}
]

tax_details = {
    "subtotal": 3035.70,
    "discount": 100.00,
    "sgst": 150.00,
    "cgst": 150.00,
    "total": 3235.70,
    "amount_words": "Three Thousand Two Hundred Thirty-Five Rupees and Seventy Paisa Only"
}


if __name__ == "__main__":
    # Get all the fields from the user
    invoice_details["number"] = input("Enter Invoice Number: ")
    invoice_details["date"] = input("Enter Invoice Date (DD-MM-YYYY): ")
    invoice_details["customer"] = input("Enter Customer Name: ")
    invoice_details["state"] = input("Enter State Code: ")
    items = []
    while True:
        item = {}
        item["name"] = input("Enter Item Name: ")
        item["hsn"] = input("Enter HSN Code: ")
        item["pack"] = input("Enter Pack Size: ")
        item["qty"] = float(input("Enter Quantity: "))
        item["free"] = float(input("Enter Free Quantity: "))
        item["rate"] = float(input("Enter Rate: "))
        item["amount"] = item["qty"] * item["rate"]
        confirm_flag = input(f"Check item{item}:" + "\n" + "Confirm? (y/n): ").lower()
        items.append(item)
        if input("Add another item? (y/n): ").lower() != "y":
            break

def calculate_tax():
    tax_details = {}
    tax_details["subtotal"] = sum(item["amount"] for item in items)
    tax_details["discount"] = float(input("Enter Discount Amount: "))
    tax_details["sgst"] = tax_details["subtotal"] * 0.05
    tax_details["cgst"] = tax_details["subtotal"] * 0.05
    tax_details["total"] = tax_details["subtotal"] - tax_details["discount"] + tax_details["sgst"] + tax_details["cgst"]
    tax_details["amount_words"] = num2words(tax_details["total"], lang="en_IN")
    return tax_details
# Generate the PDF
generate_invoice("dynamic_invoice.pdf", invoice_details, items, tax_details)
