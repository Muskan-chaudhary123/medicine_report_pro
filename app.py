from flask import Flask, request, render_template, send_file
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from num2words import num2words
import io

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/generate_invoice', methods=['POST'])
def generate_invoice():
    invoice_details = {
        "number": request.form['number'],
        "date": request.form['date'],
        "customer": request.form['customer'],
        "state": request.form['state']
    }

    items = []
    for i in range(len(request.form.getlist('item_name'))):
        item = {
            "name": request.form.getlist('item_name')[i],
            "hsn": request.form.getlist('item_hsn')[i],
            "pack": request.form.getlist('item_pack')[i],
            "qty": float(request.form.getlist('item_qty')[i]),
            "free": float(request.form.getlist('item_free')[i]),
            "rate": float(request.form.getlist('item_rate')[i]),
            "amount": float(request.form.getlist('item_qty')[i]) * float(request.form.getlist('item_rate')[i])
        }
        items.append(item)

    tax_details = calculate_tax(items)

    buffer = io.BytesIO()
    create_pdf(buffer, invoice_details, items, tax_details)
    buffer.seek(0)

    return send_file(buffer, as_attachment=True, download_name='invoice.pdf', mimetype='application/pdf')

def calculate_tax(items):
    tax_details = {}
    tax_details["subtotal"] = sum(item["amount"] for item in items)
    tax_details["discount"] = float(request.form['discount'])
    tax_details["sgst"] = tax_details["subtotal"] * 0.05
    tax_details["cgst"] = tax_details["subtotal"] * 0.05
    tax_details["total"] = tax_details["subtotal"] - tax_details["discount"] + tax_details["sgst"] + tax_details["cgst"]
    tax_details["amount_words"] = num2words(tax_details["total"], lang="en_IN")
    return tax_details

def create_pdf(buffer, invoice_details, items, tax_details):
    width, height = letter
    pdf = canvas.Canvas(buffer, pagesize=letter)

    pdf.setFillColor(colors.HexColor("#FFC0CB"))
    pdf.rect(0, 0, width, height, fill=1, stroke=0)

    margin = 20
    pdf.setStrokeColor(colors.black)
    pdf.setLineWidth(2)
    pdf.rect(margin, margin, width - 2 * margin, height - 2 * margin, stroke=1, fill=0)

    pdf.setFillColor(colors.black)
    pdf.setFont("Helvetica-Bold", 16)
    text_width = pdf.stringWidth("ESTIMATE", "Helvetica-Bold", 16)
    pdf.drawString((width - text_width) / 2, height - 10, "ESTIMATE")

    pdf.setFont("Helvetica", 10)
    pdf.drawString(50, 750, f"TO: {invoice_details['customer']}")
    pdf.drawString(50, 735, f"State: {invoice_details['state']}")
    pdf.drawString(400, 750, f"ESTIMATE NO: {invoice_details['number']}")
    pdf.drawString(400, 735, f"DATED: {invoice_details['date']}")

    y_pos = 690
    pdf.setFont("Helvetica-Bold", 10)
    headers = ["PARTICULARS", "HSN | PACK", "QTY | FREE", "RATE", "AMOUNT"]
    x_positions = [50, 200, 300, 380, 450]

    for i, header in enumerate(headers):
        pdf.drawString(x_positions[i], y_pos, header)

    pdf.setFont("Helvetica", 10)
    y_pos -= 20

    for item in items:
        pdf.drawString(50, y_pos, item["name"])
        pdf.drawString(200, y_pos, f"{item['hsn']} | {item['pack']}")
        pdf.drawString(300, y_pos, f"{item['qty']} | {item['free']}")
        pdf.drawString(380, y_pos, str(item["rate"]))
        pdf.drawString(450, y_pos, str(item["amount"]))
        y_pos -= 20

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

    pdf.save()

if __name__ == '__main__':
    app.run(debug=True)