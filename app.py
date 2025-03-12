from flask import Flask, request, render_template, send_file, jsonify
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from num2words import num2words
import io
import sqlite3

from config import font_type, header_info, psfont_name, discount, s_gst, c_gst, subtotal, bg_colour, total, amount_word, \
    invoice_num, item_amount, invoice_date, hsn_code, customer_name, customer_state, quantity, free, rate, name, pack, \
    text
from invoice_db import store_data

app = Flask(__name__)

@app.route('/items', methods=['GET'])
def get_items():
    conn = sqlite3.connect('invoice_data.db')
    cursor = conn.cursor()
    cursor.execute("SELECT name, qty,amount FROM items")
    items = cursor.fetchall()
    conn.close()

    items_list = [{"item_name": item[0], "quantity":item[1],"amount": item[2]} for item in items]
    return render_template('items.html', items=items_list)


@app.route('/')
def index():
    return render_template('index.html')

@app.route('/generate_invoice', methods=['POST'])
def generate_invoice():
    invoice_details = {
        invoice_num: request.form[invoice_num],
        invoice_date: request.form[invoice_date],
        customer_name: request.form[customer_name],
        customer_state: request.form[customer_state]
    }

    items = []
    for i in range(len(request.form.getlist('item_name'))):
        item = {
            name: request.form.getlist('item_name')[i],
            hsn_code: request.form.getlist('item_hsn')[i],
            pack: request.form.getlist('item_pack')[i],
            quantity: float(request.form.getlist('item_qty')[i]),
            free: float(request.form.getlist('item_free')[i]),
            rate: float(request.form.getlist('item_rate')[i]),
            item_amount: float(request.form.getlist('item_qty')[i]) * float(request.form.getlist('item_rate')[i])
        }
        items.append(item)

    tax_details = calculate_tax(items)

    buffer = io.BytesIO()
    store_data(invoice_details, items,tax_details)
    create_pdf(buffer, invoice_details, items, tax_details)
    buffer.seek(0)

    return send_file(buffer, as_attachment=True, download_name='invoice.pdf', mimetype='application/pdf')

def calculate_tax(items):
    tax_details = {}
    tax_details[subtotal] = sum(item[item_amount] for item in items)
    tax_details[discount] = float(request.form[discount])
    tax_details[s_gst] = tax_details[subtotal] * 0.05
    tax_details[c_gst] = tax_details[subtotal] * 0.05
    tax_details[total] = tax_details[subtotal] - tax_details[discount] + tax_details[s_gst] + tax_details[c_gst]
    tax_details[amount_word] = num2words(tax_details[total], lang="en_IN")
    return tax_details

def create_pdf(buffer, invoice_details, items, tax_details):
    width, height = letter
    pdf = canvas.Canvas(buffer, pagesize=letter)

    pdf.setFillColor(colors.HexColor(bg_colour))
    pdf.rect(0, 0, width, height, fill=1, stroke=0)

    margin = 20
    pdf.setStrokeColor(colors.black)
    pdf.setLineWidth(2)
    pdf.rect(margin, margin, width - 2 * margin, height - 2 * margin, stroke=1, fill=0)

    pdf.setFillColor(colors.black)
    pdf.setFont(font_type, 16)
    text_width = pdf.stringWidth(text, font_type, 16)
    pdf.drawString((width - text_width) / 2, height - 10, text)

    pdf.setFont(font_type, 10)
    pdf.drawString(50, 750, f"TO: {invoice_details[customer_name]}")
    pdf.drawString(50, 735, f"State: {invoice_details[customer_state]}")
    pdf.drawString(400, 750, f"ESTIMATE NO: {invoice_details[invoice_num]}")
    pdf.drawString(400, 735, f"DATED: {invoice_details[invoice_date]}")

    y_pos = 690
    pdf.setFont(font_type, 10)
    headers = header_info
    x_positions = [50, 200, 300, 380, 450]

    for i, header in enumerate(headers):
        pdf.drawString(x_positions[i], y_pos, header)

    pdf.setFont(psfont_name, 10)
    y_pos -= 20

    for item in items:
        pdf.drawString(50, y_pos, item[name])
        pdf.drawString(200, y_pos, f"{item[hsn_code]} | {item[pack]}")
        pdf.drawString(300, y_pos, f"{item[quantity]} | {item[free]}")
        pdf.drawString(380, y_pos, str(item[rate]))
        pdf.drawString(450, y_pos, str(item[item_amount]))
        y_pos -= 20

    y_pos -= 20
    pdf.setFont(psfont_name, 10)
    pdf.drawString(50, y_pos, f"SUB TOTAL: {tax_details[subtotal]}")
    y_pos -= 15
    pdf.drawString(50, y_pos, f"DISCOUNT: {tax_details[discount]}")
    y_pos -= 15
    pdf.drawString(50, y_pos, f"SGST: {tax_details[s_gst]}")
    y_pos -= 15
    pdf.drawString(50, y_pos, f"CGST: {tax_details[c_gst]}")

    y_pos -= 25
    pdf.setFont(font_type, 12)
    pdf.drawString(50, y_pos, f"TOTAL: {tax_details[total]}")
    y_pos -= 20
    pdf.drawString(50, y_pos, f"Rs. {tax_details[amount_word]}")

    pdf.save()

if __name__ == '__main__':
    app.run(debug=False)