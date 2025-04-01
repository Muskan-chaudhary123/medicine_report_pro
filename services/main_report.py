from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib import colors


def generate_invoice(filename="estimate_invoice.pdf"):
    width, height = letter  # Page dimensions
    pdf = canvas.Canvas(filename, pagesize=letter)

    # Set Background Color (Light Pink)
    pdf.setFillColor(colors.HexColor("#0FC0CB"))
    pdf.rect(0, 0, width, height, fill=1, stroke=0)  # Cover whole page with pink

    # Draw Border (Leaving Some Margin)
    margin = 40
    pdf.setStrokeColor(colors.black)  # Black border
    pdf.setLineWidth(2)  # Border thickness
    pdf.rect(margin, margin, width - 2 * margin, height - 2 * margin, stroke=1, fill=0)

    # Set text color to black
    pdf.setFillColor(colors.black)

    # Draw "ESTIMATE" at the center above the border
    pdf.setFont("Helvetica-Bold", 16)
    text_width = pdf.stringWidth("ESTIMATE", "Helvetica-Bold", 16)
    pdf.drawString((width - text_width) / 2, height - 10, "ESTIMATE")  # Place it outside the top border

    # Header details
    pdf.setFont("Helvetica", 10)
    pdf.drawString(400, 750, "ESTIMATE NO: IL-09801")
    pdf.drawString(400, 735, "DATED: 09-12-2024")
    pdf.drawString(50, 730, "TO: M/S CASH SALE")
    pdf.drawString(50, 715, "State: 09")

    # Table headers
    pdf.setFont("Helvetica-Bold", 10)
    pdf.drawString(50, 690, "PARTICULARS")
    pdf.drawString(200, 690, "HSN | PACK")
    pdf.drawString(300, 690, "QTY | FREE")
    pdf.drawString(380, 690, "RATE")
    pdf.drawString(450, 690, "AMOUNT")

    pdf.setFont("Helvetica", 10)
    pdf.drawString(50, 670, "OXUM SPRAY")
    pdf.drawString(200, 670, "3004 | 100ML")
    pdf.drawString(300, 670, "10.00 | 0")
    pdf.drawString(380, 670, "228.5")
    pdf.drawString(450, 670, "2285.70")

    # Summary
    pdf.drawString(50, 640, "SUB TOTAL: 2285.70")
    pdf.drawString(50, 625, "DISCOUNT: 91.43")
    pdf.drawString(50, 610, "SGST: 131.66")
    pdf.drawString(50, 595, "CGST: 131.66")

    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(50, 570, "TOTAL: 2458.00")
    pdf.drawString(50, 550, "Rs. Two Thousand Four Hundred Fifty Eight Only")

    # Save the PDF
    pdf.save()
    print(f"Invoice saved as {filename}")


# Generate the PDF
generate_invoice()
