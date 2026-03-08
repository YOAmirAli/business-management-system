from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.styles import ParagraphStyle  # type: ignore
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
import os
from datetime import datetime

class PDFGenerator:
    def __init__(self):
        self.styles = None  # Don't initialize styles here
        os.makedirs('reports', exist_ok=True)
    
    def _setup_styles(self):
        """Setup custom paragraph styles - called internally"""
        if self.styles is not None:
            return  # Already set up
            
        self.styles = getSampleStyleSheet()
        
        # Title style
        if 'Title' not in self.styles:
            self.styles.add(ParagraphStyle(
                name='Title',
                parent=self.styles['Heading1'],
                fontSize=24,
                textColor=colors.HexColor('#2E4053'),
                alignment=TA_CENTER,
                spaceAfter=30
            ))
        
        # Subtitle style
        if 'Subtitle' not in self.styles:
            self.styles.add(ParagraphStyle(
                name='Subtitle',
                parent=self.styles['Heading2'],
                fontSize=14,
                textColor=colors.HexColor('#5D6D7E'),
                alignment=TA_CENTER,
                spaceAfter=20
            ))
        
        # Normal text
        if 'Normal_Center' not in self.styles:
            self.styles.add(ParagraphStyle(
                name='Normal_Center',
                parent=self.styles['Normal'],
                alignment=TA_CENTER
            ))
        
        # Table header style
        if 'TableHeader' not in self.styles:
            self.styles.add(ParagraphStyle(
                name='TableHeader',
                parent=self.styles['Normal'],
                fontSize=10,
                textColor=colors.white,
                alignment=TA_CENTER,
                backColor=colors.HexColor('#2C3E50')
            ))
    
    def _convert_to_dict(self, row):
        """Convert sqlite3.Row to dictionary if needed"""
        if hasattr(row, 'keys'):  # It's a Row object
            return dict(row)
        return row
    
    def generate_invoice(self, customer_name, items, total_amount, invoice_no, date):
        """Generate invoice PDF"""
        self._setup_styles()
        
        filename = f"reports/invoice_{invoice_no}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        doc = SimpleDocTemplate(filename, pagesize=A4)
        story = []
        
        # Title
        story.append(Paragraph("INVOICE", self.styles['Title']))
        story.append(Spacer(1, 0.2*inch))
        
        # Invoice details
        details_data = [
            [Paragraph(f"<b>Invoice No:</b> {invoice_no}", self.styles['Normal']),
             Paragraph(f"<b>Date:</b> {date}", self.styles['Normal'])],
            [Paragraph(f"<b>Customer:</b> {customer_name}", self.styles['Normal']),
             Paragraph(f"<b>Total Amount:</b> PKR {total_amount:,.2f}", self.styles['Normal'])]
        ]
        
        details_table = Table(details_data, colWidths=[3.5*inch, 3.5*inch])
        details_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOX', (0, 0), (-1, -1), 0.5, colors.grey),
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#F8F9F9')),
        ]))
        story.append(details_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Items table
        if items:
            headers = ['Description', 'Quantity', 'Price', 'Total']
            table_data = [headers]
            
            for item in items:
                item_dict = self._convert_to_dict(item)
                table_data.append([
                    item_dict.get('description', ''),
                    str(item_dict.get('quantity', 0)),
                    f"PKR {item_dict.get('price', 0):,.2f}",
                    f"PKR {item_dict.get('total', 0):,.2f}"
                ])
            
            # Add total row
            table_data.append(['', '', 'Total:', f"PKR {total_amount:,.2f}"])
            
            items_table = Table(table_data, colWidths=[3*inch, 1*inch, 1.5*inch, 1.5*inch])
            items_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2C3E50')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 11),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -2), colors.HexColor('#FFFFFF')),
                ('TEXTCOLOR', (0, 1), (-1, -2), colors.black),
                ('ALIGN', (1, 1), (2, -2), 'CENTER'),
                ('ALIGN', (3, 1), (3, -2), 'RIGHT'),
                ('FONTNAME', (0, 1), (-1, -2), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -2), 10),
                ('GRID', (0, 0), (-1, -2), 0.5, colors.grey),
                ('BOX', (0, -1), (-1, -1), 0.5, colors.black),
                ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
                ('ALIGN', (0, -1), (2, -1), 'RIGHT'),
                ('ALIGN', (3, -1), (3, -1), 'RIGHT'),
                ('BACKGROUND', (0, -1), (2, -1), colors.HexColor('#F8F9F9')),
                ('BACKGROUND', (3, -1), (3, -1), colors.HexColor('#F8F9F9')),
            ]))
            story.append(items_table)
        else:
            story.append(Paragraph("No items in this invoice.", self.styles['Normal_Center']))
        
        # Footer
        story.append(Spacer(1, 0.5*inch))
        story.append(Paragraph("Thank you for your business!", self.styles['Normal_Center']))
        story.append(Paragraph("For any queries, contact us at: support@business.com", self.styles['Normal_Center']))
        
        doc.build(story)
        return filename
    
    def generate_customer_invoice(self, customer_name, transactions, date_range=None, invoice_no=None):
        """Generate customer invoice in proper format like example"""
        self._setup_styles()
        
        if invoice_no is None:
            invoice_no = f"INV-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        filename = f"reports/invoice_{customer_name.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        doc = SimpleDocTemplate(filename, pagesize=A4)
        story = []
        
        # Title
        story.append(Paragraph("INVOICE", self.styles['Title']))
        story.append(Spacer(1, 0.2*inch))
        
        # Customer info at top
        story.append(Paragraph(f"<b>Customer:</b> {customer_name}", self.styles['Normal']))
        story.append(Paragraph(f"<b>Invoice No:</b> {invoice_no}", self.styles['Normal']))
        story.append(Paragraph(f"<b>Date:</b> {datetime.now().strftime('%d/%m/%Y')}", self.styles['Normal']))
        story.append(Spacer(1, 0.3*inch))
        
        # Items table - Use your desired format
        headers = ['Date', 'Description', 'Rate', 'Qty', 'Total Amount']
        table_data = [headers]
        
        total_amount = 0
        
        for trans in transactions:
            trans_dict = self._convert_to_dict(trans)
            
            # Get transaction details
            trans_date = trans_dict.get('date', '')
            description = trans_dict.get('description', '') or 'Sale'
            amount = trans_dict.get('amount', 0)
            
            # Extract just date part (remove time if exists)
            if trans_date:
                trans_date = trans_date.split()[0]
            
            # For sales: amount is total, so calculate rate and quantity
            # For simplicity, assume quantity = 1 and rate = amount
            quantity = 1
            rate = amount
            row_total = amount
            
            table_data.append([
                trans_date,
                description[:30],  # Limit description length
                f"PKR {rate:,.2f}",
                str(quantity),
                f"PKR {row_total:,.2f}"
            ])
            
            total_amount += row_total
        
        # Add empty rows (optional)
        for _ in range(3):
            table_data.append(['', '', '', '', ''])
        
        # Add total row
        table_data.append(['', '', '', 'Total Amount', f"PKR {total_amount:,.2f}"])
        
        items_table = Table(table_data, colWidths=[1.2*inch, 3*inch, 1.2*inch, 0.8*inch, 1.5*inch])
        items_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2C3E50')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -5), colors.HexColor('#FFFFFF')),
            ('TEXTCOLOR', (0, 1), (-1, -5), colors.black),
            ('ALIGN', (0, 1), (0, -5), 'CENTER'),
            ('ALIGN', (2, 1), (4, -5), 'RIGHT'),
            ('FONTNAME', (0, 1), (-1, -5), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -5), 10),
            ('GRID', (0, 0), (-1, -5), 0.5, colors.grey),
            ('BOX', (0, -1), (-1, -1), 1, colors.black),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ('ALIGN', (0, -1), (3, -1), 'RIGHT'),
            ('ALIGN', (4, -1), (4, -1), 'RIGHT'),
            ('BACKGROUND', (0, -1), (3, -1), colors.HexColor('#F8F9F9')),
            ('BACKGROUND', (4, -1), (4, -1), colors.HexColor('#F8F9F9')),
        ]))
        story.append(items_table)
        
        # Footer
        story.append(Spacer(1, 0.5*inch))
        story.append(Paragraph("Thank you for your business!", self.styles['Normal_Center']))
        story.append(Paragraph("For any queries, contact us at: support@business.com", self.styles['Normal_Center']))
        
        doc.build(story)
        return filename
    
    def generate_vendor_invoice(self, vendor_name, transactions, date_range=None, invoice_no=None):
        """Generate vendor invoice (similar to customer invoice)"""
        return self.generate_customer_invoice(vendor_name, transactions, date_range, invoice_no)
    
    def generate_statement(self, title, records, customer_info, start_date=None, end_date=None, total_balance=0):
        """Generate customer/vendor statement"""
        self._setup_styles()
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"reports/statement_{timestamp}.pdf"
        doc = SimpleDocTemplate(filename, pagesize=A4)
        story = []
        
        # Title
        story.append(Paragraph(title, self.styles['Title']))
        
        # Date range if provided
        if start_date and end_date:
            story.append(Paragraph(f"Period: {start_date} to {end_date}", self.styles['Subtitle']))
        
        # Customer/Vendor info
        story.append(Spacer(1, 0.2*inch))
        info_text = f"<b>Name:</b> {customer_info.get('name', '')}<br/>"
        if customer_info.get('phone'):
            info_text += f"<b>Phone:</b> {customer_info.get('phone', '')}<br/>"
        if customer_info.get('email'):
            info_text += f"<b>Email:</b> {customer_info.get('email', '')}<br/>"
        
        story.append(Paragraph(info_text, self.styles['Normal']))
        story.append(Spacer(1, 0.3*inch))
        
        # Records table
        if records:
            headers = ['Date', 'Description', 'Type', 'Amount', 'Balance']
            table_data = [headers]
            
            balance = 0
            for record in records:
                record_dict = self._convert_to_dict(record)
                amount = record_dict.get('amount', 0)
                trans_type = record_dict.get('type', '')
                
                # Update balance based on transaction type
                if trans_type in ['sale', 'purchase']:
                    balance += amount
                elif trans_type == 'payment':
                    balance -= amount
                else:
                    # Default: add amount
                    balance += amount
                
                table_data.append([
                    record_dict.get('date', ''),
                    record_dict.get('description', ''),
                    trans_type.title(),
                    f"PKR {amount:,.2f}",
                    f"PKR {balance:,.2f}"
                ])
            
            # Add total row
            table_data.append(['', '', '', 'Total Balance:', f"PKR {total_balance:,.2f}"])
            
            records_table = Table(table_data, colWidths=[1.2*inch, 2.5*inch, 1*inch, 1.3*inch, 1.3*inch])
            records_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2C3E50')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -2), colors.HexColor('#FFFFFF')),
                ('TEXTCOLOR', (0, 1), (-1, -2), colors.black),
                ('ALIGN', (0, 1), (0, -2), 'CENTER'),
                ('ALIGN', (3, 1), (-1, -2), 'RIGHT'),
                ('FONTNAME', (0, 1), (-1, -2), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -2), 9),
                ('GRID', (0, 0), (-1, -2), 0.5, colors.grey),
                ('BOX', (0, -1), (-1, -1), 0.5, colors.black),
                ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
                ('ALIGN', (0, -1), (3, -1), 'RIGHT'),
                ('BACKGROUND', (0, -1), (3, -1), colors.HexColor('#F8F9F9')),
                ('BACKGROUND', (4, -1), (4, -1), colors.HexColor('#F8F9F9')),
            ]))
            story.append(records_table)
        else:
            story.append(Paragraph("No transactions found for the selected period.", self.styles['Normal_Center']))
        
        # Footer
        story.append(Spacer(1, 0.5*inch))
        story.append(Paragraph("Generated on: " + datetime.now().strftime('%Y-%m-%d %H:%M:%S'), self.styles['Normal_Center']))
        story.append(Paragraph("This is a computer generated statement.", self.styles['Normal_Center']))
        
        doc.build(story)
        return filename
    
    def generate_statement_with_running_balance(self, title, transactions, customer_info, 
                                               start_date=None, end_date=None, 
                                               opening_balance=0, closing_balance=0):
        """Generate statement with running balance as shown in the example"""
        self._setup_styles()
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"reports/statement_{customer_info['name']}_{timestamp}.pdf"
        doc = SimpleDocTemplate(filename, pagesize=A4)
        story = []
        
        # Title
        story.append(Paragraph("CUSTOMER LEDGER", self.styles['Title']))
        story.append(Spacer(1, 0.2*inch))
        
        # Customer info at top
        story.append(Paragraph(f"<b>Customer:</b> {customer_info['name']}", self.styles['Normal']))
        
        if start_date and end_date:
            story.append(Paragraph(f"<b>Period:</b> {start_date} to {end_date}", self.styles['Normal']))
        
        story.append(Spacer(1, 0.3*inch))
        
        # Table with running balance
        headers = ['Date', 'Description', 'Sales Amount', 'Rcv Amount', 'Balance']
        table_data = [headers]
        
        # Add opening balance row
        table_data.append([
            start_date or datetime.now().strftime('%Y-%m-%d'),
            'Opening Balance',
            '',
            '',
            f"PKR {opening_balance:,.2f}"
        ])
        
        running_balance = opening_balance
        
        # Add transaction rows
        for trans in transactions:
            trans_date = trans.get('date', '')
            if trans_date:
                # Extract just date part
                trans_date = trans_date.split()[0] if ' ' in trans_date else trans_date
            
            description = trans.get('description', '')
            invoice_no = trans.get('invoice_no', '')
            
            # Build description with invoice number if available
            full_description = description
            if invoice_no:
                full_description = f"{description} Invoice #{invoice_no}"
            
            # Get amounts based on transaction type
            sales_amount = trans.get('sales_amount', 0)
            rcv_amount = trans.get('payment_amount', 0)
            
            # Update running balance
            if sales_amount > 0:
                running_balance += sales_amount
            else:
                running_balance -= rcv_amount
            
            table_data.append([
                trans_date,
                full_description[:50],  # Limit description length
                f"PKR {sales_amount:,.2f}" if sales_amount > 0 else '',
                f"PKR {rcv_amount:,.2f}" if rcv_amount > 0 else '',
                f"PKR {running_balance:,.2f}"
            ])
        
        # Add empty rows (optional)
        for _ in range(3):
            table_data.append(['', '', '', '', ''])
        
        # Add closing balance row
        table_data.append(['', '', '', 'Closing Balance:', f"PKR {closing_balance:,.2f}"])
        
        # Create table
        items_table = Table(table_data, colWidths=[1.2*inch, 3*inch, 1.2*inch, 1.2*inch, 1.5*inch])
        items_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2C3E50')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -5), colors.HexColor('#FFFFFF')),
            ('TEXTCOLOR', (0, 1), (-1, -5), colors.black),
            ('ALIGN', (0, 1), (0, -5), 'CENTER'),
            ('ALIGN', (2, 1), (4, -5), 'RIGHT'),
            ('FONTNAME', (0, 1), (-1, -5), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -5), 10),
            ('GRID', (0, 0), (-1, -5), 0.5, colors.grey),
            ('BOX', (0, -1), (-1, -1), 1, colors.black),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ('ALIGN', (0, -1), (3, -1), 'RIGHT'),
            ('ALIGN', (4, -1), (4, -1), 'RIGHT'),
            ('BACKGROUND', (0, -1), (3, -1), colors.HexColor('#F8F9F9')),
            ('BACKGROUND', (4, -1), (4, -1), colors.HexColor('#F8F9F9')),
        ]))
        story.append(items_table)
        
        # Summary section
        story.append(Spacer(1, 0.5*inch))
        story.append(Paragraph(f"<b>Opening Balance:</b> PKR {opening_balance:,.2f}", self.styles['Normal']))
        story.append(Paragraph(f"<b>Closing Balance:</b> PKR {closing_balance:,.2f}", self.styles['Normal']))
        
        if closing_balance > 0:
            story.append(Paragraph(f"<b>Outstanding Balance:</b> PKR {closing_balance:,.2f} (Amount Receivable)", 
                                 self.styles['Normal']))
            story.append(Paragraph("Please make the payment at your earliest convenience.", self.styles['Normal']))
        elif closing_balance < 0:
            story.append(Paragraph(f"<b>Advance Balance:</b> PKR {abs(closing_balance):,.2f} (Amount Payable)", 
                                 self.styles['Normal']))
        else:
            story.append(Paragraph("<b>Balance Clear:</b> No outstanding amount", self.styles['Normal']))
        
        # Footer
        story.append(Spacer(1, 0.5*inch))
        story.append(Paragraph("Generated on: " + datetime.now().strftime('%Y-%m-%d %H:%M:%S'), self.styles['Normal_Center']))
        story.append(Paragraph("This is a computer generated statement.", self.styles['Normal_Center']))
        
        doc.build(story)
        return filename
    
    def generate_expense_report(self, expenses, date_range, total_amount):
        """Generate expense report PDF for date range"""
        self._setup_styles()
        
        filename = f"reports/expense_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        doc = SimpleDocTemplate(filename, pagesize=A4)
        story = []
        
        # Title
        story.append(Paragraph("EXPENSE REPORT", self.styles['Title']))
        story.append(Paragraph(f"Period: {date_range}", self.styles['Subtitle']))
        story.append(Spacer(1, 0.3*inch))
        
        # Summary
        summary_text = f"<b>Total Expenses:</b> PKR {total_amount:,.2f}<br/><b>Number of Expenses:</b> {len(expenses)}"
        story.append(Paragraph(summary_text, self.styles['Normal']))
        story.append(Spacer(1, 0.3*inch))
        
        # Expenses table
        if expenses:
            headers = ['Date', 'Category', 'Description', 'Amount']
            table_data = [headers]
            
            for expense in expenses:
                expense_dict = self._convert_to_dict(expense)
                table_data.append([
                    expense_dict.get('date', ''),
                    expense_dict.get('category', ''),
                    expense_dict.get('description', ''),
                    f"PKR {expense_dict.get('amount', 0):,.2f}"
                ])
            
            # Add total row
            table_data.append(['', '', 'TOTAL:', f"PKR {total_amount:,.2f}"])
            
            expenses_table = Table(table_data, colWidths=[1.2*inch, 1.5*inch, 3*inch, 1.3*inch])
            expenses_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2C3E50')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -2), colors.HexColor('#FFFFFF')),
                ('TEXTCOLOR', (0, 1), (-1, -2), colors.black),
                ('ALIGN', (0, 1), (0, -2), 'CENTER'),
                ('ALIGN', (3, 1), (3, -2), 'RIGHT'),
                ('FONTNAME', (0, 1), (-1, -2), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -2), 9),
                ('GRID', (0, 0), (-1, -2), 0.5, colors.grey),
                ('BOX', (0, -1), (-1, -1), 0.5, colors.black),
                ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
                ('ALIGN', (0, -1), (2, -1), 'RIGHT'),
                ('ALIGN', (3, -1), (3, -1), 'RIGHT'),
                ('BACKGROUND', (0, -1), (2, -1), colors.HexColor('#F8F9F9')),
                ('BACKGROUND', (3, -1), (3, -1), colors.HexColor('#F8F9F9')),
            ]))
            story.append(expenses_table)
        else:
            story.append(Paragraph("No expenses found for this period.", self.styles['Normal_Center']))
        
        # Footer
        story.append(Spacer(1, 0.5*inch))
        story.append(Paragraph("Generated on: " + datetime.now().strftime('%Y-%m-%d %H:%M:%S'), self.styles['Normal_Center']))
        
        doc.build(story)
        return filename
    
    def generate_inventory_report(self, products):
        """Generate inventory report PDF"""
        self._setup_styles()
        
        filename = f"reports/inventory_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        
        # Create PDF using canvas for simplicity
        c = canvas.Canvas(filename, pagesize=A4)
        width, height = A4
        
        # Title
        c.setFont("Helvetica-Bold", 18)
        c.drawString(100, height - 50, "INVENTORY REPORT")
        c.setFont("Helvetica", 10)
        c.drawString(100, height - 70, f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Summary line
        c.setFont("Helvetica-Bold", 11)
        c.drawString(100, height - 90, f"Total Products: {len(products)}")
        
        # Table headers
        y = height - 120
        c.setFont("Helvetica-Bold", 10)
        c.drawString(50, y, "Product Name")
        c.drawString(200, y, "Description")
        c.drawString(350, y, "Quantity")
        c.drawString(420, y, "Price")
        c.drawString(480, y, "Value")
        c.drawString(540, y, "Low Stock")
        
        y -= 20
        c.setFont("Helvetica", 9)
        
        total_value = 0
        low_stock_count = 0
        
        for product in products:
            product_dict = self._convert_to_dict(product)
            
            # Calculate item value
            item_value = product_dict.get('quantity', 0) * product_dict.get('price', 0)
            total_value += item_value
            
            # Check if low stock
            is_low_stock = product_dict.get('quantity', 0) <= product_dict.get('low_stock_threshold', 0)
            if is_low_stock:
                low_stock_count += 1
            
            # Draw product row
            c.drawString(50, y, product_dict.get('name', '')[:25])
            c.drawString(200, y, (product_dict.get('description', '') or '')[:25])
            c.drawString(350, y, str(product_dict.get('quantity', 0)))
            c.drawString(420, y, f"{product_dict.get('price', 0):,.2f}")
            c.drawString(480, y, f"{item_value:,.2f}")
            c.drawString(540, y, str(product_dict.get('low_stock_threshold', 0)))
            
            y -= 15
            
            if y < 100:  # New page
                c.showPage()
                y = height - 50
                c.setFont("Helvetica", 9)
        
        # Summary section
        y = y - 30
        c.setFont("Helvetica-Bold", 12)
        c.drawString(100, y, "SUMMARY")
        
        y -= 20
        c.setFont("Helvetica", 11)
        c.drawString(100, y, f"Total Inventory Value: PKR {total_value:,.2f}")
        
        y -= 20
        c.drawString(100, y, f"Number of Products: {len(products)}")
        
        y -= 20
        if low_stock_count > 0:
            c.setFillColorRGB(1, 0, 0)  # Red for low stock warning
            c.drawString(100, y, f"Low Stock Items: {low_stock_count} (⚠️ Needs attention)")
            c.setFillColorRGB(0, 0, 0)  # Reset to black
        else:
            c.drawString(100, y, f"Low Stock Items: {low_stock_count}")
        
        # Footer
        y = y - 40
        c.setFont("Helvetica-Oblique", 9)
        c.drawString(100, y, "End of Inventory Report")
        
        c.save()
        return filename
    
    def generate_sales_report(self, sales_data, start_date, end_date, total_sales):
        """Generate sales report PDF"""
        self._setup_styles()
        
        filename = f"reports/sales_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        doc = SimpleDocTemplate(filename, pagesize=A4)
        story = []
        
        # Title
        story.append(Paragraph("SALES REPORT", self.styles['Title']))
        story.append(Paragraph(f"Period: {start_date} to {end_date}", self.styles['Subtitle']))
        story.append(Spacer(1, 0.3*inch))
        
        # Summary
        summary_text = f"<b>Total Sales:</b> PKR {total_sales:,.2f}<br/><b>Number of Sales:</b> {len(sales_data)}"
        story.append(Paragraph(summary_text, self.styles['Normal']))
        story.append(Spacer(1, 0.3*inch))
        
        # Sales table
        if sales_data:
            headers = ['Date', 'Customer', 'Invoice No', 'Amount', 'Description']
            table_data = [headers]
            
            for sale in sales_data:
                sale_dict = self._convert_to_dict(sale)
                table_data.append([
                    sale_dict.get('date', ''),
                    sale_dict.get('customer_name', ''),
                    sale_dict.get('invoice_no', ''),
                    f"PKR {sale_dict.get('amount', 0):,.2f}",
                    sale_dict.get('description', '')[:50]
                ])
            
            # Add total row
            table_data.append(['', '', '', 'TOTAL:', f"PKR {total_sales:,.2f}"])
            
            sales_table = Table(table_data, colWidths=[1.2*inch, 1.5*inch, 1.2*inch, 1.2*inch, 2*inch])
            sales_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2C3E50')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -2), colors.HexColor('#FFFFFF')),
                ('TEXTCOLOR', (0, 1), (-1, -2), colors.black),
                ('ALIGN', (0, 1), (0, -2), 'CENTER'),
                ('ALIGN', (3, 1), (3, -2), 'RIGHT'),
                ('FONTNAME', (0, 1), (-1, -2), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -2), 9),
                ('GRID', (0, 0), (-1, -2), 0.5, colors.grey),
                ('BOX', (0, -1), (-1, -1), 0.5, colors.black),
                ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
                ('ALIGN', (0, -1), (3, -1), 'RIGHT'),
                ('BACKGROUND', (0, -1), (3, -1), colors.HexColor('#F8F9F9')),
                ('BACKGROUND', (4, -1), (4, -1), colors.HexColor('#F8F9F9')),
            ]))
            story.append(sales_table)
        else:
            story.append(Paragraph("No sales found for this period.", self.styles['Normal_Center']))
        
        # Footer
        story.append(Spacer(1, 0.5*inch))
        story.append(Paragraph("Generated on: " + datetime.now().strftime('%Y-%m-%d %H:%M:%S'), self.styles['Normal_Center']))
        
        doc.build(story)
        return filename
    
    def generate_vendor_statement_with_running_balance(self, title, transactions, vendor_info, 
                                                      start_date=None, end_date=None, 
                                                      opening_balance=0, closing_balance=0):
        """Generate vendor statement with running balance"""
        self._setup_styles()
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"reports/statement_{vendor_info['name']}_{timestamp}.pdf"
        doc = SimpleDocTemplate(filename, pagesize=A4)
        story = []
        
        # Title
        story.append(Paragraph("VENDOR LEDGER", self.styles['Title']))
        story.append(Spacer(1, 0.2*inch))
        
        # Vendor info at top
        story.append(Paragraph(f"<b>Vendor:</b> {vendor_info['name']}", self.styles['Normal']))
        
        if start_date and end_date:
            story.append(Paragraph(f"<b>Period:</b> {start_date} to {end_date}", self.styles['Normal']))
        
        story.append(Spacer(1, 0.3*inch))
        
        # Table with running balance
        headers = ['Date', 'Description', 'Purchase Amount', 'Payment', 'Balance']
        table_data = [headers]
        
        # Add opening balance row
        table_data.append([
            start_date or datetime.now().strftime('%Y-%m-%d'),
            'Opening Balance',
            '',
            '',
            f"PKR {opening_balance:,.2f}"
        ])
        
        running_balance = opening_balance
        
        # Add transaction rows
        for trans in transactions:
            trans_date = trans.get('date', '')
            if trans_date:
                # Extract just date part
                trans_date = trans_date.split()[0] if ' ' in trans_date else trans_date
            
            description = trans.get('description', '')
            
            # Get amounts based on transaction type
            purchase_amount = trans.get('purchase_amount', 0)
            payment_amount = trans.get('payment_amount', 0)
            
            # Update running balance
            if purchase_amount > 0:
                running_balance += purchase_amount
            else:
                running_balance -= payment_amount
            
            table_data.append([
                trans_date,
                description[:50],  # Limit description length
                f"PKR {purchase_amount:,.2f}" if purchase_amount > 0 else '',
                f"PKR {payment_amount:,.2f}" if payment_amount > 0 else '',
                f"PKR {running_balance:,.2f}"
            ])
        
        # Add empty rows (optional)
        for _ in range(3):
            table_data.append(['', '', '', '', ''])
        
        # Add closing balance row
        table_data.append(['', '', '', 'Closing Balance:', f"PKR {closing_balance:,.2f}"])
        
        # Create table
        items_table = Table(table_data, colWidths=[1.2*inch, 3*inch, 1.2*inch, 1.2*inch, 1.5*inch])
        items_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2C3E50')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -5), colors.HexColor('#FFFFFF')),
            ('TEXTCOLOR', (0, 1), (-1, -5), colors.black),
            ('ALIGN', (0, 1), (0, -5), 'CENTER'),
            ('ALIGN', (2, 1), (4, -5), 'RIGHT'),
            ('FONTNAME', (0, 1), (-1, -5), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -5), 10),
            ('GRID', (0, 0), (-1, -5), 0.5, colors.grey),
            ('BOX', (0, -1), (-1, -1), 1, colors.black),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ('ALIGN', (0, -1), (3, -1), 'RIGHT'),
            ('ALIGN', (4, -1), (4, -1), 'RIGHT'),
            ('BACKGROUND', (0, -1), (3, -1), colors.HexColor('#F8F9F9')),
            ('BACKGROUND', (4, -1), (4, -1), colors.HexColor('#F8F9F9')),
        ]))
        story.append(items_table)
        
        # Summary section
        story.append(Spacer(1, 0.5*inch))
        story.append(Paragraph(f"<b>Opening Balance:</b> PKR {opening_balance:,.2f}", self.styles['Normal']))
        story.append(Paragraph(f"<b>Closing Balance:</b> PKR {closing_balance:,.2f}", self.styles['Normal']))
        
        if closing_balance > 0:
            story.append(Paragraph(f"<b>Amount Payable:</b> PKR {closing_balance:,.2f} (To be paid to vendor)", 
                                 self.styles['Normal']))
        elif closing_balance < 0:
            story.append(Paragraph(f"<b>Advance Payment:</b> PKR {abs(closing_balance):,.2f} (Received from vendor)", 
                                 self.styles['Normal']))
        else:
            story.append(Paragraph("<b>Balance Clear:</b> No outstanding amount", self.styles['Normal']))
        
        # Footer
        story.append(Spacer(1, 0.5*inch))
        story.append(Paragraph("Generated on: " + datetime.now().strftime('%Y-%m-%d %H:%M:%S'), self.styles['Normal_Center']))
        story.append(Paragraph("This is a computer generated statement.", self.styles['Normal_Center']))
        
        doc.build(story)
        return filename