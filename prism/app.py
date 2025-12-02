from flask import Flask, render_template, request, send_file
from fpdf import FPDF
import io
import datetime

app = Flask(__name__)

class InvoicePDF(FPDF):
    def header(self):
        self.set_font('helvetica', 'B', 20)
        self.cell(0, 10, 'INVOICE', align='C', new_x="LMARGIN", new_y="NEXT")
        self.ln(10)

    def footer(self):
        self.set_y(-15)
        self.set_font('helvetica', 'I', 8)
        self.cell(0, 10, f'Page {self.page_no()}/{{nb}}', align='C')

def create_pdf(data):
    pdf = InvoicePDF()
    pdf.add_page()
    pdf.set_font('helvetica', '', 12)

    # Sender and Client Info
    pdf.set_font('helvetica', 'B', 12)
    pdf.cell(90, 10, 'From:', border=0)
    pdf.cell(90, 10, 'To:', border=0, new_x="LMARGIN", new_y="NEXT")

    pdf.set_font('helvetica', '', 12)

    sender_x = pdf.get_x()
    sender_y = pdf.get_y()
    pdf.multi_cell(90, 6, f"{data['sender_name']}\n{data['sender_address']}")

    pdf.set_xy(sender_x + 95, sender_y)
    pdf.multi_cell(90, 6, f"{data['client_name']}\n{data['client_address']}")

    pdf.ln(20)

    # Date
    pdf.cell(0, 10, f"Date: {datetime.date.today().strftime('%Y-%m-%d')}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(10)

    # Table Header
    pdf.set_font('helvetica', 'B', 12)
    pdf.cell(100, 10, 'Description', border=1)
    pdf.cell(30, 10, 'Qty', border=1, align='C')
    pdf.cell(30, 10, 'Price', border=1, align='C')
    pdf.cell(30, 10, 'Total', border=1, align='C', new_x="LMARGIN", new_y="NEXT")

    # Table Body
    pdf.set_font('helvetica', '', 12)
    grand_total = 0

    items = zip(data['descriptions'], data['quantities'], data['prices'])

    for desc, qty, price in items:
        try:
            qty = float(qty)
            price = float(price)
            total = qty * price
            grand_total += total
        except ValueError:
            continue

        pdf.cell(100, 10, str(desc), border=1)
        pdf.cell(30, 10, str(qty), border=1, align='C')
        pdf.cell(30, 10, f"{price:.2f}", border=1, align='R')
        pdf.cell(30, 10, f"{total:.2f}", border=1, align='R', new_x="LMARGIN", new_y="NEXT")

    pdf.ln(5)

    # Total
    pdf.set_font('helvetica', 'B', 12)
    pdf.cell(160, 10, 'Grand Total', border=1, align='R')
    pdf.cell(30, 10, f"{grand_total:.2f}", border=1, align='R', new_x="LMARGIN", new_y="NEXT")

    return pdf

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/generate', methods=['POST'])
def generate():
    data = {
        'sender_name': request.form.get('sender_name', ''),
        'sender_address': request.form.get('sender_address', ''),
        'client_name': request.form.get('client_name', ''),
        'client_address': request.form.get('client_address', ''),
        'descriptions': request.form.getlist('item_desc[]'),
        'quantities': request.form.getlist('item_qty[]'),
        'prices': request.form.getlist('item_price[]'),
    }

    pdf = create_pdf(data)

    # Save to a bytes buffer
    pdf_bytes = pdf.output()
    buffer = io.BytesIO(pdf_bytes)
    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name='invoice.pdf',
        mimetype='application/pdf'
    )

if __name__ == '__main__':
    app.run(debug=True, port=5000)
