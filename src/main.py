import tkinter as tk
from tkinter import ttk, messagebox, Menu
import os
import sys
import traceback
from datetime import datetime, timedelta

# Add src to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import Database
from ui.dashboard import Dashboard
from ui.inventory import InventoryManager
from ui.customer_ledger import CustomerLedger
from ui.vendor_ledger import VendorLedger
from ui.expenses import ExpenseManager
from ui.whatsapp import WhatsAppManager
from utils import create_backup

class BusinessManagementSystem:
    def __init__(self, root):
        self.root = root
        self.db = Database()
        self.setup_ui()
        self.show_dashboard()
        
    def setup_ui(self):
        """Setup main application window"""
        self.root.title("Business Management System")
        self.root.geometry("1200x700")
        self.root.configure(bg='#2C3E50')
        
        # Center window on screen
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
        
        # Create menu bar
        self.create_menu()
        
        # Create sidebar
        self.create_sidebar()
        
        # Main content area
        self.content_frame = tk.Frame(self.root, bg='white')
        self.content_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Status bar
        self.create_status_bar()
        
    def create_menu(self):
        """Create menu bar"""
        menubar = Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Dashboard", command=self.show_dashboard)
        file_menu.add_separator()
        file_menu.add_command(label="Backup Database", command=self.backup_database)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        
        # Modules menu
        modules_menu = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Modules", menu=modules_menu)
        modules_menu.add_command(label="Inventory", command=self.show_inventory)
        modules_menu.add_command(label="Customer Ledger", command=self.show_customer_ledger)
        modules_menu.add_command(label="Vendor Ledger", command=self.show_vendor_ledger)
        modules_menu.add_command(label="Expenses", command=self.show_expenses)
        modules_menu.add_command(label="WhatsApp", command=self.show_whatsapp)
        
        # Reports menu
        reports_menu = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Reports", menu=reports_menu)
        reports_menu.add_command(label="Generate Reports", command=self.generate_all_reports)
        reports_menu.add_separator()
        reports_menu.add_command(label="Inventory Report", command=self.generate_inventory_report)
        reports_menu.add_command(label="Sales Report", command=self.generate_sales_report)
        reports_menu.add_command(label="Expense Report", command=self.generate_expense_report)
        reports_menu.add_command(label="Vendor Report", command=self.generate_vendor_report)
        reports_menu.add_command(label="Customer Report", command=self.generate_customer_report)
        
        # Tools menu
        tools_menu = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Tools", menu=tools_menu)
        tools_menu.add_command(label="Data Backup", command=self.backup_database)
        
        # Help menu
        help_menu = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self.show_about)
        
    def create_sidebar(self):
        """Create sidebar with navigation buttons"""
        sidebar = tk.Frame(self.root, bg='#34495E', width=200)
        sidebar.pack(side=tk.LEFT, fill=tk.Y)
        sidebar.pack_propagate(False)
        
        # Logo/Title
        title_frame = tk.Frame(sidebar, bg='#2C3E50', height=80)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)
        
        title_label = tk.Label(title_frame, text="Business\nManager", 
                              font=("Arial", 16, "bold"), bg='#2C3E50', fg='white')
        title_label.pack(expand=True)
        
        # Navigation buttons
        nav_buttons = [
            ("🏠 Dashboard", self.show_dashboard),
            ("📦 Inventory", self.show_inventory),
            ("👥 Customers", self.show_customer_ledger),
            ("🏢 Vendors", self.show_vendor_ledger),
            ("💰 Expenses", self.show_expenses),
            ("💬 WhatsApp", self.show_whatsapp),
            ("📊 Reports", self.generate_all_reports),
            ("🔄 Backup", self.backup_database),
        ]
        
        for text, command in nav_buttons:
            btn = tk.Button(sidebar, text=text, command=command,
                          bg='#34495E', fg='white', font=("Arial", 11),
                          anchor='w', padx=20, pady=15,
                          relief=tk.FLAT, cursor='hand2')
            btn.pack(fill=tk.X)
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg='#2C3E50'))
            btn.bind("<Leave>", lambda e, b=btn: b.config(bg='#34495E'))
        
        # Spacer
        tk.Frame(sidebar, bg='#34495E', height=20).pack(fill=tk.X)
        
        # Current time
        self.time_label = tk.Label(sidebar, text="", font=("Arial", 10), 
                                  bg='#34495E', fg='#BDC3C7')
        self.time_label.pack(side=tk.BOTTOM, pady=10)
        self.update_time()
        
    def create_status_bar(self):
        """Create status bar"""
        status_bar = tk.Frame(self.root, bg='#2C3E50', height=30)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        status_bar.pack_propagate(False)
        
        # Status message
        self.status_label = tk.Label(status_bar, text="Ready", 
                                    bg='#2C3E50', fg='white', font=("Arial", 10))
        self.status_label.pack(side=tk.LEFT, padx=10)
        
        # Database status
        db_status = tk.Label(status_bar, text="● Online", 
                           bg='#2C3E50', fg='#2ECC71', font=("Arial", 10))
        db_status.pack(side=tk.RIGHT, padx=10)
        
    def update_time(self):
        """Update current time in sidebar"""
        current_time = datetime.now().strftime("%I:%M %p\n%b %d, %Y")
        self.time_label.config(text=current_time)
        self.root.after(1000, self.update_time)
        
    def clear_content(self):
        """Clear content frame"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
            
    def show_dashboard(self):
        """Show dashboard"""
        self.clear_content()
        self.status_label.config(text="Viewing Dashboard")
        Dashboard(self.content_frame, self.db)
        
    def show_inventory(self):
        """Show inventory management"""
        self.clear_content()
        self.status_label.config(text="Managing Inventory")
        InventoryManager(self.content_frame, self.db)
        
    def show_customer_ledger(self):
        """Show customer ledger"""
        self.clear_content()
        self.status_label.config(text="Managing Customer Ledger")
        CustomerLedger(self.content_frame, self.db)
        
    def show_vendor_ledger(self):
        """Show vendor ledger"""
        self.clear_content()
        self.status_label.config(text="Managing Vendor Ledger")
        VendorLedger(self.content_frame, self.db)
        
    def show_expenses(self):
        """Show expense management"""
        self.clear_content()
        self.status_label.config(text="Managing Expenses")
        ExpenseManager(self.content_frame, self.db)
        
    def show_whatsapp(self):
        """Show WhatsApp manager"""
        self.clear_content()
        self.status_label.config(text="WhatsApp Messaging")
        WhatsAppManager(self.content_frame, self.db)
        
    def backup_database(self):
        """Create database backup"""
        try:
            if create_backup():
                messagebox.showinfo("Success", "Database backup created successfully!")
                self.status_label.config(text="Backup created successfully")
            else:
                messagebox.showerror("Error", "Failed to create backup")
        except Exception as e:
            messagebox.showerror("Error", f"Backup failed: {str(e)}")
            
    def generate_all_reports(self):
        """Generate all reports"""
        # Create reports dialog
        reports_window = tk.Toplevel(self.root)
        reports_window.title("Generate Reports")
        reports_window.geometry("500x400")
        reports_window.configure(bg='white')
        
        tk.Label(reports_window, text="📊 Generate Reports", 
                font=("Arial", 16, "bold"), bg='white', fg='#2C3E50').pack(pady=20)
        
        # Reports frame
        reports_frame = tk.Frame(reports_window, bg='white')
        reports_frame.pack(padx=30, pady=10)
        
        # Inventory Report Button
        tk.Button(reports_frame, text="📦 Inventory Report", 
                 command=self.generate_inventory_report,
                 bg='#3498DB', fg='white', font=("Arial", 12),
                 width=25, height=2, cursor='hand2').pack(pady=10)
        
        # Sales Report Button
        tk.Button(reports_frame, text="💰 Sales Report", 
                 command=self.generate_sales_report,
                 bg='#2ECC71', fg='white', font=("Arial", 12),
                 width=25, height=2, cursor='hand2').pack(pady=10)
        
        # Expense Report Button
        tk.Button(reports_frame, text="💸 Expense Report", 
                 command=self.generate_expense_report,
                 bg='#9B59B6', fg='white', font=("Arial", 12),
                 width=25, height=2, cursor='hand2').pack(pady=10)
        
        # Vendor Report Button
        tk.Button(reports_frame, text="🏢 Vendor Report", 
                 command=self.generate_vendor_report,
                 bg='#F39C12', fg='white', font=("Arial", 12),
                 width=25, height=2, cursor='hand2').pack(pady=10)
        
        # Customer Report Button
        tk.Button(reports_frame, text="👥 Customer Report", 
                 command=self.generate_customer_report,
                 bg='#E74C3C', fg='white', font=("Arial", 12),
                 width=25, height=2, cursor='hand2').pack(pady=10)
        
        # Close button
        tk.Button(reports_window, text="Close", command=reports_window.destroy,
                 bg='#95A5A6', fg='white', font=("Arial", 10),
                 width=15).pack(pady=20)
    
    def generate_inventory_report(self):
        """Generate inventory report"""
        from pdf.generator import PDFGenerator
        
        try:
            # Get all products
            products = self.db.fetch_all("""
                SELECT name, description, quantity, price, low_stock_threshold 
                FROM products 
                ORDER BY name
            """)
            
            if not products:
                messagebox.showinfo("No Data", "No products found to generate report")
                return
            
            # Convert to list of dictionaries if needed
            if products and hasattr(products[0], 'keys'):
                # Already dict-like (sqlite3.Row objects)
                products_list = products
            else:
                # Convert to list of dicts
                products_list = []
                for product in products:
                    products_list.append({
                        'name': product[0],
                        'description': product[1],
                        'quantity': product[2],
                        'price': product[3],
                        'low_stock_threshold': product[4]
                    })
            
            # Generate PDF
            pdf_gen = PDFGenerator()
            filename = pdf_gen.generate_inventory_report(products_list)
            
            if os.path.exists(filename):
                messagebox.showinfo("Success", f"Inventory report generated!\n\nFile: {os.path.basename(filename)}")
                
                # Ask to open file
                if messagebox.askyesno("Open File", "Do you want to open the PDF file?"):
                    try:
                        os.startfile(filename)
                    except:
                        # Cross-platform file opening
                        import subprocess
                        import platform
                        if platform.system() == "Darwin":  # macOS
                            subprocess.run(["open", filename])
                        else:  # Linux
                            subprocess.run(["xdg-open", filename])
            else:
                messagebox.showerror("Error", "Failed to create PDF file")
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate inventory report: {str(e)}\n\nDetails: {traceback.format_exc()}")
    
    def generate_sales_report(self):
        """Generate sales report"""
        from tkinter import simpledialog
        from pdf.generator import PDFGenerator
        
        # Ask for date range
        start_date = simpledialog.askstring("Start Date", 
                                           "Enter start date (YYYY-MM-DD):",
                                           initialvalue=(datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d'))
        
        if not start_date:
            return
        
        end_date = simpledialog.askstring("End Date", 
                                         "Enter end date (YYYY-MM-DD):",
                                         initialvalue=datetime.now().strftime('%Y-%m-%d'))
        
        if not end_date:
            return
        
        try:
            # Get sales data - use date() function for proper comparison
            sales = self.db.fetch_all("""
                SELECT ct.date, c.name as customer_name, ct.invoice_no, ct.amount, ct.description
                FROM customer_transactions ct
                JOIN customers c ON ct.customer_id = c.id
                WHERE ct.type = 'sale' AND date(ct.date) BETWEEN date(?) AND date(?)
                ORDER BY ct.date
            """, (start_date, end_date))
            
            if not sales:
                messagebox.showinfo("No Data", f"No sales found between {start_date} and {end_date}")
                return
            
            # Calculate total sales
            total_sales = sum(sale['amount'] for sale in sales)
            
            # Generate PDF
            pdf_gen = PDFGenerator()
            filename = pdf_gen.generate_sales_report(sales, start_date, end_date, total_sales)
            
            if os.path.exists(filename):
                messagebox.showinfo("Success", f"Sales report generated!\n\nFile: {os.path.basename(filename)}")
                
                # Ask to open file
                if messagebox.askyesno("Open File", "Do you want to open the PDF file?"):
                    try:
                        os.startfile(filename)
                    except:
                        # Cross-platform file opening
                        import subprocess
                        import platform
                        if platform.system() == "Darwin":  # macOS
                            subprocess.run(["open", filename])
                        else:  # Linux
                            subprocess.run(["xdg-open", filename])
            else:
                messagebox.showerror("Error", "Failed to create PDF file")
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate sales report: {str(e)}\n\nDetails: {traceback.format_exc()}")
    
    def generate_expense_report(self):
        """Generate expense report"""
        from tkinter import simpledialog
        from pdf.generator import PDFGenerator
        
        # Ask for date range
        start_date = simpledialog.askstring("Start Date", 
                                           "Enter start date (YYYY-MM-DD):",
                                           initialvalue=(datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d'))
        
        if not start_date:
            return
        
        end_date = simpledialog.askstring("End Date", 
                                         "Enter end date (YYYY-MM-DD):",
                                         initialvalue=datetime.now().strftime('%Y-%m-%d'))
        
        if not end_date:
            return
        
        try:
            # Get expenses for date range
            expenses = self.db.fetch_all("""
                SELECT date, category, description, amount 
                FROM expenses 
                WHERE date BETWEEN ? AND ?
                ORDER BY date
            """, (start_date, end_date))
            
            if not expenses:
                messagebox.showinfo("No Data", f"No expenses found between {start_date} and {end_date}")
                return
            
            # Calculate total
            total_amount = sum(expense['amount'] for expense in expenses)
            period = f"{start_date} to {end_date}"
            
            # Generate PDF
            pdf_gen = PDFGenerator()
            filename = pdf_gen.generate_expense_report(expenses, period, total_amount)
            
            if os.path.exists(filename):
                messagebox.showinfo("Success", f"Expense report generated!\n\nFile: {os.path.basename(filename)}")
                
                # Ask to open file
                if messagebox.askyesno("Open File", "Do you want to open the PDF file?"):
                    try:
                        os.startfile(filename)
                    except:
                        # Cross-platform file opening
                        import subprocess
                        import platform
                        if platform.system() == "Darwin":  # macOS
                            subprocess.run(["open", filename])
                        else:  # Linux
                            subprocess.run(["xdg-open", filename])
            else:
                messagebox.showerror("Error", "Failed to create PDF file")
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate expense report: {str(e)}\n\nDetails: {traceback.format_exc()}")
    
    def generate_vendor_report(self):
        """Generate vendor report"""
        from tkinter import simpledialog
        
        # Ask for date range
        start_date = simpledialog.askstring("Start Date", 
                                           "Enter start date (YYYY-MM-DD):",
                                           initialvalue=(datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d'))
        
        if not start_date:
            return
        
        end_date = simpledialog.askstring("End Date", 
                                         "Enter end date (YYYY-MM-DD):",
                                         initialvalue=datetime.now().strftime('%Y-%m-%d'))
        
        if not end_date:
            return
        
        # Get vendor transactions
        vendors = self.db.fetch_all("""
            SELECT v.name, v.phone, v.email, v.created_at,
                   SUM(CASE WHEN vt.type = 'purchase' THEN vt.amount ELSE 0 END) as total_purchases,
                   SUM(CASE WHEN vt.type = 'payment' THEN vt.amount ELSE 0 END) as total_payments
            FROM vendors v
            LEFT JOIN vendor_transactions vt ON v.id = vt.vendor_id AND vt.date BETWEEN ? AND ?
            GROUP BY v.id
            ORDER BY v.name
        """, (start_date, end_date))
        
        if not vendors:
            messagebox.showinfo("No Data", f"No vendor data found")
            return
        
        # Generate simple vendor report
        filename = f"reports/vendor_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        os.makedirs('reports', exist_ok=True)
        
        from reportlab.lib.pagesizes import A4
        from reportlab.pdfgen import canvas
        
        c = canvas.Canvas(filename, pagesize=A4)
        width, height = A4
        
        # Title
        c.setFont("Helvetica-Bold", 16)
        c.drawString(100, height - 50, "VENDOR REPORT")
        c.setFont("Helvetica", 10)
        c.drawString(100, height - 70, f"Period: {start_date} to {end_date}")
        c.drawString(100, height - 85, f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Table headers
        y = height - 110
        c.setFont("Helvetica-Bold", 10)
        c.drawString(50, y, "Vendor Name")
        c.drawString(200, y, "Purchases")
        c.drawString(300, y, "Payments")
        c.drawString(400, y, "Balance")
        
        y -= 20
        c.setFont("Helvetica", 9)
        
        total_purchases = 0
        total_payments = 0
        
        for vendor in vendors:
            c.drawString(50, y, vendor['name'][:25])
            c.drawString(200, y, f"PKR {vendor['total_purchases'] or 0:,.2f}")
            c.drawString(300, y, f"PKR {vendor['total_payments'] or 0:,.2f}")
            c.drawString(400, y, f"PKR {(vendor['total_purchases'] or 0) - (vendor['total_payments'] or 0):,.2f}")
            
            total_purchases += vendor['total_purchases'] or 0
            total_payments += vendor['total_payments'] or 0
            
            y -= 15
            
            if y < 50:  # New page
                c.showPage()
                y = height - 50
                c.setFont("Helvetica", 9)
        
        # Summary
        y = y - 20
        c.setFont("Helvetica-Bold", 11)
        c.drawString(50, y, "SUMMARY")
        
        y -= 20
        c.setFont("Helvetica", 10)
        c.drawString(50, y, f"Total Vendors: {len(vendors)}")
        
        y -= 20
        c.drawString(50, y, f"Total Purchases: PKR {total_purchases:,.2f}")
        
        y -= 20
        c.drawString(50, y, f"Total Payments: PKR {total_payments:,.2f}")
        
        y -= 20
        net_balance = total_purchases - total_payments
        c.drawString(50, y, f"Net Balance: PKR {net_balance:,.2f}")
        
        c.save()
        
        messagebox.showinfo("Success", f"Vendor report generated!\n\nFile: {os.path.basename(filename)}")
        
        # Ask to open file
        if messagebox.askyesno("Open File", "Do you want to open the PDF file?"):
            os.startfile(filename)
    
    def generate_customer_report(self):
        """Generate customer report"""
        from tkinter import simpledialog
        
        # Ask for date range
        start_date = simpledialog.askstring("Start Date", 
                                           "Enter start date (YYYY-MM-DD):",
                                           initialvalue=(datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d'))
        
        if not start_date:
            return
        
        end_date = simpledialog.askstring("End Date", 
                                         "Enter end date (YYYY-MM-DD):",
                                         initialvalue=datetime.now().strftime('%Y-%m-%d'))
        
        if not end_date:
            return
        
        # Get customer data
        customers = self.db.fetch_all("""
            SELECT c.name, c.phone, c.email, c.balance, c.created_at,
                   SUM(CASE WHEN ct.type = 'sale' THEN ct.amount ELSE 0 END) as total_sales,
                   SUM(CASE WHEN ct.type = 'payment' THEN ct.amount ELSE 0 END) as total_payments
            FROM customers c
            LEFT JOIN customer_transactions ct ON c.id = ct.customer_id AND ct.date BETWEEN ? AND ?
            GROUP BY c.id
            ORDER BY c.name
        """, (start_date, end_date))
        
        if not customers:
            messagebox.showinfo("No Data", f"No customer data found")
            return
        
        # Generate simple customer report
        filename = f"reports/customer_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        os.makedirs('reports', exist_ok=True)
        
        from reportlab.lib.pagesizes import A4
        from reportlab.pdfgen import canvas
        
        c = canvas.Canvas(filename, pagesize=A4)
        width, height = A4
        
        # Title
        c.setFont("Helvetica-Bold", 16)
        c.drawString(100, height - 50, "CUSTOMER REPORT")
        c.setFont("Helvetica", 10)
        c.drawString(100, height - 70, f"Period: {start_date} to {end_date}")
        c.drawString(100, height - 85, f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Table headers
        y = height - 110
        c.setFont("Helvetica-Bold", 10)
        c.drawString(50, y, "Customer Name")
        c.drawString(200, y, "Sales")
        c.drawString(300, y, "Payments")
        c.drawString(400, y, "Balance")
        
        y -= 20
        c.setFont("Helvetica", 9)
        
        total_sales = 0
        total_payments = 0
        
        for customer in customers:
            c.drawString(50, y, customer['name'][:25])
            c.drawString(200, y, f"PKR {customer['total_sales'] or 0:,.2f}")
            c.drawString(300, y, f"PKR {customer['total_payments'] or 0:,.2f}")
            c.drawString(400, y, f"PKR {customer['balance']:,.2f}")
            
            total_sales += customer['total_sales'] or 0
            total_payments += customer['total_payments'] or 0
            
            y -= 15
            
            if y < 50:  # New page
                c.showPage()
                y = height - 50
                c.setFont("Helvetica", 9)
        
        # Summary
        y = y - 20
        c.setFont("Helvetica-Bold", 11)
        c.drawString(50, y, "SUMMARY")
        
        y -= 20
        c.setFont("Helvetica", 10)
        c.drawString(50, y, f"Total Customers: {len(customers)}")
        
        y -= 20
        c.drawString(50, y, f"Total Sales: PKR {total_sales:,.2f}")
        
        y -= 20
        c.drawString(50, y, f"Total Payments: PKR {total_payments:,.2f}")
        
        y -= 20
        net_receivable = total_sales - total_payments
        c.drawString(50, y, f"Net Receivable: PKR {net_receivable:,.2f}")
        
        c.save()
        
        messagebox.showinfo("Success", f"Customer report generated!\n\nFile: {os.path.basename(filename)}")
        
        # Ask to open file
        if messagebox.askyesno("Open File", "Do you want to open the PDF file?"):
            os.startfile(filename)
        
    def show_about(self):
        """Show about dialog"""
        about_text = """Business Management System v1.0

A desktop application for managing:
- Product Inventory
- Customer & Vendor Ledgers
- Monthly Expenses
- PDF Generation
- WhatsApp Integration

Developed with Python + Tkinter + SQLite
© 2024 All Rights Reserved"""
        
        messagebox.showinfo("About", about_text)

def main():
    """Main function"""
    root = tk.Tk()
    app = BusinessManagementSystem(root)
    root.mainloop()

if __name__ == "__main__":
    main()