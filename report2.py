from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, letter
from reportlab.pdfgen import canvas
from num2words import num2words


def get_attr(obj, key, default=""):
    if isinstance(obj, dict):
        return obj.get(key, default)
    return getattr(obj, key, default)

def generate_invoice(invoice_data, medicines, pdf_path):
    doctor = get_attr(invoice_data, 'doctor', 'N/A')
    number = get_attr(invoice_data, 'number', 'N/A')
    date = get_attr(invoice_data, 'date', 'N/A')
    state = get_attr(invoice_data, 'state', 'N/A')
    discount = float(get_attr(invoice_data, 'discount', 0))

    c = canvas.Canvas(pdf_path, pagesize=landscape(letter))
    width, height = landscape(letter)


    c.setFillColorRGB(1, 0.75, 0.79)
    c.rect(0, 0, width, height, fill=True, stroke=False)

    # Invoice Header
    c.setFillColor(colors.black)
    c.setFont("Helvetica-Bold", 12)

    # Centered Estimate Title
    c.drawCentredString(421, 550, "ESTIMATE")
    c.line(350, 545, 500, 545)  # Underline ESTIMATE

    # Invoice Details
    c.setFont("Helvetica-Bold", 10)
    c.drawString(50, 530, f"TO: {doctor}")
    c.drawString(500, 530, f"ESTIMATE NO: {number}")
    c.drawString(650, 530, f"DATED: {date}")
    c.drawString(50, 510, f"STATE: {state}")

    # Table Headers
    c.setFont("Helvetica-Bold", 10)
    y_position = 490
    headers = ["PARTICULARS", "HSN", "PACK", "QTY", "FREE", "RATE", "SGST", "CGST", "AMOUNT", "MRP", "BATCH / EXP"]
    x_positions = [50, 150, 200, 250, 300, 350, 400, 450, 500, 580, 650]

    for i, header in enumerate(headers):
        c.drawString(x_positions[i], y_position, header)

    # Solid Line below headers
    c.line(50, y_position - 5, 792 - 50, y_position - 5)

    # Table Data
    total_amount = 0
    total_sgst = 0
    total_cgst = 0
    total_discount = 0
    total_items = len(medicines)

    #total_discount = float(invoice_data.get("discount", 0))
    total_discount = float(get_attr(invoice_data, "discount", 0))
    y_position -= 15
    for med in medicines:
        name = get_attr(med, "name", "")
        hsn = get_attr(med, "hsn_code", "")
        pack = get_attr(med, "pack", "")
        qty = int(get_attr(med, "qty", 0))
        selling_price = float(get_attr(med, "selling_price", 0))
        mrp = float(get_attr(med, "mrp", 0))
        batch = get_attr(med, "batch", "")
        expiry = get_attr(med, "expiry", "")

        amount = qty * selling_price
        sgst = amount * 0.05
        cgst = amount * 0.05

        c.setFont("Helvetica", 10)
        values = [name, hsn, pack, str(qty), "0", f"{selling_price:.2f}", f"{sgst:.2f}", f"{cgst:.2f}", f"{amount:.2f}",
                  f"{mrp:.2f}", f"{batch} / {expiry}"]

        for i, value in enumerate(values):
            c.drawString(x_positions[i], y_position, value)

        total_amount += amount
        total_sgst += sgst
        total_cgst += cgst

        y_position -= 15
    y_position = 50  # Set it to the bottom margin

    # Summary Table
    c.setLineWidth(1)
    c.line(50, y_position + 40, 792 - 50, y_position + 40)

    c.setFont("Helvetica-Bold", 10)
    summary_headers = ["SUB TOTAL", "DISCOUNT", "SGST", "CGST", "CR/DR NOTE", "NET TOTAL", "PARTY TOTAL", "ITEMS"]

    net_total = total_amount - total_discount
    total_sgst = net_total * 0.05
    total_cgst = net_total * 0.05
    grand_total = net_total + total_sgst + total_cgst

    summary_values = [
        f"{total_amount:.2f}", f"{total_discount:.2f}", f"{total_sgst:.2f}", f"{total_cgst:.2f}",
        "N/A", f"{grand_total:.2f}",
        f"{grand_total:.2f}", f"{total_items}"
    ]

    x_summary_positions = [50, 150, 220, 280, 340, 420, 520, 620]

    # Header
    for i, header in enumerate(summary_headers):
        c.drawString(x_summary_positions[i], y_position + 25, header)

    # Values
    for i, value in enumerate(summary_values):
        c.drawString(x_summary_positions[i], y_position + 10, value)

    c.line(50, y_position + 5, 792 - 50, y_position + 5)

    # Amount in Words (Fixing long decimal issue)
    rounded_total = round(float(grand_total)) if grand_total else 0 # Round to nearest integer
    amount_in_words =num2words(rounded_total, lang='en').capitalize() + " Only"

    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y_position - 15, f"Rs. {amount_in_words}")

    # Save the PDF
    c.save()