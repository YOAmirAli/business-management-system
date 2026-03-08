import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import datetime, timedelta
import os
import webbrowser
import urllib.parse

class VendorLedger:
    def __init__(self, parent, db):
        self.parent = parent
        self.db = db
        self.setup_ui()
        self.load_vendors()
        self.generated_pdf_path = None
        
    def setup_ui(self):
        """Setup vendor ledger UI"""
        self.window = tk.Toplevel(self.parent)
        self.window.title("Vendor Ledger")
        self.window.geometry("1200x700")
        self.window.configure(bg='white')
        
        # Title
        title_label = tk.Label(self.window, text="Vendor Management", 
                              font=("Arial", 18, "bold"), bg='white', fg='#2C3E50')
        title_label.pack(pady=(20, 10))
        
        # Main container
        main_container = tk.Frame(self.window, bg='white')
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Left panel - Vendor list
        left_panel = tk.Frame(main_container, bg='white')
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Vendor list title
        tk.Label(left_panel, text="Vendors", font=("Arial", 14, "bold"), 
                bg='white', fg='#34495E').pack(anchor='w', pady=(0, 10))
        
        # Search frame
        search_frame = tk.Frame(left_panel, bg='white')
        search_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(search_frame, text="Search:", bg='white', fg='#34495E').pack(side=tk.LEFT)
        self.search_entry = tk.Entry(search_frame, width=30, font=("Arial", 11))
        self.search_entry.pack(side=tk.LEFT, padx=10)
        
        tk.Button(search_frame, text="Search", command=self.search_vendors,
                 bg='#3498DB', fg='white', font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        
        tk.Button(search_frame, text="Show All", command=self.load_vendors,
                 bg='#95A5A6', fg='white', font=("Arial", 10)).pack(side=tk.LEFT)
        
        # Vendor treeview
        tree_frame = tk.Frame(left_panel, bg='white')
        tree_frame.pack(fill=tk.BOTH, expand=True)
        
        columns = ('ID', 'Name', 'Phone', 'Balance')
        self.vendor_tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
        
        # Define headings
        for col in columns:
            self.vendor_tree.heading(col, text=col)
            if col == 'ID':
                self.vendor_tree.column(col, width=50)
            elif col == 'Balance':
                self.vendor_tree.column(col, width=120)
            else:
                self.vendor_tree.column(col, width=150)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.vendor_tree.yview)
        self.vendor_tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.vendor_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Bind selection
        self.vendor_tree.bind('<<TreeviewSelect>>', self.on_vendor_select)
        
        # Right panel - Vendor details and transactions
        right_panel = tk.Frame(main_container, bg='white', width=400)
        right_panel.pack(side=tk.RIGHT, fill=tk.Y, padx=(20, 0))
        right_panel.pack_propagate(False)
        
        # Vendor details frame
        details_frame = tk.Frame(right_panel, bg='white', relief=tk.RAISED, bd=2)
        details_frame.pack(fill=tk.X, pady=(0, 20))
        
        tk.Label(details_frame, text="Vendor Details", font=("Arial", 12, "bold"), 
                bg='white', fg='#34495E').pack(pady=10)
        
        # Details form
        form_frame = tk.Frame(details_frame, bg='white')
        form_frame.pack(padx=20, pady=10)
        
        # Name
        tk.Label(form_frame, text="Name:", bg='white', fg='#34495E').grid(row=0, column=0, sticky='w', pady=5)
        self.vendor_name_entry = tk.Entry(form_frame, width=25, font=("Arial", 11))
        self.vendor_name_entry.grid(row=0, column=1, pady=5, padx=(10, 0))
        
        # Phone
        tk.Label(form_frame, text="Phone:", bg='white', fg='#34495E').grid(row=1, column=0, sticky='w', pady=5)
        self.vendor_phone_entry = tk.Entry(form_frame, width=25, font=("Arial", 11))
        self.vendor_phone_entry.grid(row=1, column=1, pady=5, padx=(10, 0))
        
        # Email
        tk.Label(form_frame, text="Email:", bg='white', fg='#34495E').grid(row=2, column=0, sticky='w', pady=5)
        self.vendor_email_entry = tk.Entry(form_frame, width=25, font=("Arial", 11))
        self.vendor_email_entry.grid(row=2, column=1, pady=5, padx=(10, 0))
        
        # Address
        tk.Label(form_frame, text="Address:", bg='white', fg='#34495E').grid(row=3, column=0, sticky='nw', pady=5)
        self.vendor_address_text = tk.Text(form_frame, width=25, height=3, font=("Arial", 11))
        self.vendor_address_text.grid(row=3, column=1, pady=5, padx=(10, 0))
        
        # Balance
        tk.Label(form_frame, text="Balance:", bg='white', fg='#34495E').grid(row=4, column=0, sticky='w', pady=5)
        self.vendor_balance_label = tk.Label(form_frame, text="PKR 0.00", font=("Arial", 11, "bold"), 
                                           bg='white', fg='#2C3E50')
        self.vendor_balance_label.grid(row=4, column=1, pady=5, padx=(10, 0), sticky='w')
        
        # Vendor action buttons
        vendor_button_frame = tk.Frame(details_frame, bg='white')
        vendor_button_frame.pack(pady=10)
        
        tk.Button(vendor_button_frame, text="Add Vendor", command=self.add_vendor,
                 bg='#27AE60', fg='white', font=("Arial", 10), width=15).pack(side=tk.LEFT, padx=5)
        
        tk.Button(vendor_button_frame, text="Update Vendor", command=self.update_vendor,
                 bg='#3498DB', fg='white', font=("Arial", 10), width=15).pack(side=tk.LEFT, padx=5)
        
        tk.Button(vendor_button_frame, text="Clear Form", command=self.clear_vendor_form,
                 bg='#95A5A6', fg='white', font=("Arial", 10), width=15).pack(side=tk.LEFT, padx=5)
        
        # Transactions frame
        trans_frame = tk.Frame(right_panel, bg='white', relief=tk.RAISED, bd=2)
        trans_frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(trans_frame, text="Add Transaction", font=("Arial", 12, "bold"), 
                bg='white', fg='#34495E').pack(pady=10)
        
        # Transaction type selection
        type_frame = tk.Frame(trans_frame, bg='white')
        type_frame.pack(fill=tk.X, padx=20, pady=(0, 10))
        
        self.vendor_trans_type = tk.StringVar(value="purchase")
        
        tk.Radiobutton(type_frame, text="Purchase", variable=self.vendor_trans_type, value="purchase",
                      bg='white', fg='#34495E').pack(side=tk.LEFT, padx=10)
        tk.Radiobutton(type_frame, text="Payment", variable=self.vendor_trans_type, value="payment",
                      bg='white', fg='#34495E').pack(side=tk.LEFT, padx=10)
        
        # Date
        tk.Label(trans_frame, text="Date (YYYY-MM-DD):", bg='white', fg='#34495E').pack(anchor='w', padx=20, pady=(5, 0))
        self.vendor_trans_date_entry = tk.Entry(trans_frame, width=25, font=("Arial", 11))
        self.vendor_trans_date_entry.insert(0, datetime.now().strftime('%Y-%m-%d'))
        self.vendor_trans_date_entry.pack(padx=20, pady=5, fill=tk.X)
        
        # Amount
        tk.Label(trans_frame, text="Amount (PKR):", bg='white', fg='#34495E').pack(anchor='w', padx=20, pady=(10, 0))
        self.vendor_trans_amount_entry = tk.Entry(trans_frame, width=25, font=("Arial", 11))
        self.vendor_trans_amount_entry.pack(padx=20, pady=5, fill=tk.X)
        
        # Description
        tk.Label(trans_frame, text="Description:", bg='white', fg='#34495E').pack(anchor='w', padx=20, pady=(10, 0))
        self.vendor_trans_desc_entry = tk.Entry(trans_frame, width=25, font=("Arial", 11))
        self.vendor_trans_desc_entry.pack(padx=20, pady=5, fill=tk.X)
        
        # Transaction buttons
        trans_button_frame = tk.Frame(trans_frame, bg='white')
        trans_button_frame.pack(pady=20)
        
        tk.Button(trans_button_frame, text="Add Transaction", command=self.add_vendor_transaction,
                 bg='#9B59B6', fg='white', font=("Arial", 10), width=15).pack(side=tk.LEFT, padx=5)
        
        tk.Button(trans_button_frame, text="Generate Statement", command=self.generate_vendor_statement,
                 bg='#E74C3C', fg='white', font=("Arial", 10), width=15).pack(side=tk.LEFT, padx=5)
        
        # Bottom panel - Vendor actions
        bottom_panel = tk.Frame(self.window, bg='white')
        bottom_panel.pack(fill=tk.X, padx=20, pady=20)
        
        tk.Button(bottom_panel, text="Delete Vendor", command=self.delete_vendor,
                 bg='#E74C3C', fg='white', font=("Arial", 11)).pack(side=tk.LEFT, padx=5)
        
        tk.Button(bottom_panel, text="View Transactions", command=self.view_vendor_transactions,
                 bg='#3498DB', fg='white', font=("Arial", 11)).pack(side=tk.LEFT, padx=5)
        
        tk.Button(bottom_panel, text="Send WhatsApp", command=self.send_vendor_whatsapp,
                 bg='#2ECC71', fg='white', font=("Arial", 11)).pack(side=tk.LEFT, padx=5)
        
        # Add Generate Invoice button
        tk.Button(bottom_panel, text="Generate Invoice", command=self.generate_vendor_invoice,
                 bg='#F39C12', fg='white', font=("Arial", 11)).pack(side=tk.LEFT, padx=5)
        
        # Initialize current vendor
        self.current_vendor_id = None
        
    def load_vendors(self, search_term=None):
        """Load vendors into treeview"""
        for item in self.vendor_tree.get_children():
            self.vendor_tree.delete(item)
        
        if search_term:
            query = """
                SELECT id, name, phone, balance 
                FROM vendors 
                WHERE name LIKE ? OR phone LIKE ?
                ORDER BY name
            """
            params = (f'%{search_term}%', f'%{search_term}%')
        else:
            query = """
                SELECT id, name, phone, balance 
                FROM vendors 
                ORDER BY name
            """
            params = ()
        
        vendors = self.db.fetch_all(query, params)
        
        for vendor in vendors:
            balance = vendor['balance']
            tags = ()
            if balance > 0:
                tags = ('positive_balance',)
            elif balance < 0:
                tags = ('negative_balance',)
            
            self.vendor_tree.insert('', tk.END, values=(
                vendor['id'],
                vendor['name'],
                vendor['phone'] or '',
                f"PKR {balance:,.2f}"
            ), tags=tags)
        
        # Configure tags
        self.vendor_tree.tag_configure('positive_balance', background='#D5F4E6')
        self.vendor_tree.tag_configure('negative_balance', background='#FADBD8')
        
    def search_vendors(self):
        """Search vendors by name or phone"""
        search_term = self.search_entry.get().strip()
        if search_term:
            self.load_vendors(search_term)
        else:
            self.load_vendors()
        
    def on_vendor_select(self, event):
        """Load selected vendor details"""
        selection = self.vendor_tree.selection()
        if selection:
            item = self.vendor_tree.item(selection[0])
            vendor_id = item['values'][0]
            
            # Get vendor details
            vendor = self.db.fetch_one("""
                SELECT * FROM vendors WHERE id = ?
            """, (vendor_id,))
            
            if vendor:
                self.current_vendor_id = vendor_id
                self.load_vendor_details(vendor)
                
    def load_vendor_details(self, vendor):
        """Load vendor details into form"""
        self.clear_vendor_form()
        
        self.vendor_name_entry.insert(0, vendor['name'])
        if vendor['phone']:
            self.vendor_phone_entry.insert(0, vendor['phone'])
        if vendor['email']:
            self.vendor_email_entry.insert(0, vendor['email'])
        if vendor['address']:
            self.vendor_address_text.delete(1.0, tk.END)
            self.vendor_address_text.insert(1.0, vendor['address'])
        
        self.vendor_balance_label.config(text=f"PKR {vendor['balance']:,.2f}")
        
    def clear_vendor_form(self):
        """Clear vendor form"""
        self.vendor_name_entry.delete(0, tk.END)
        self.vendor_phone_entry.delete(0, tk.END)
        self.vendor_email_entry.delete(0, tk.END)
        self.vendor_address_text.delete(1.0, tk.END)
        self.vendor_balance_label.config(text="PKR 0.00")
        self.vendor_trans_date_entry.delete(0, tk.END)
        self.vendor_trans_date_entry.insert(0, datetime.now().strftime('%Y-%m-%d'))
        self.vendor_trans_amount_entry.delete(0, tk.END)
        self.vendor_trans_desc_entry.delete(0, tk.END)
        
    def add_vendor(self):
        """Add new vendor"""
        name = self.vendor_name_entry.get().strip()
        phone = self.vendor_phone_entry.get().strip()
        email = self.vendor_email_entry.get().strip()
        address = self.vendor_address_text.get(1.0, tk.END).strip()
        
        if not name:
            messagebox.showerror("Error", "Vendor name is required")
            return
        
        query = """
            INSERT INTO vendors (name, phone, email, address)
            VALUES (?, ?, ?, ?)
        """
        params = (name, phone, email, address)
        
        try:
            self.db.execute_query(query, params)
            messagebox.showinfo("Success", "Vendor added successfully!")
            self.clear_vendor_form()
            self.load_vendors()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add vendor: {str(e)}")
            
    def update_vendor(self):
        """Update selected vendor"""
        if not self.current_vendor_id:
            messagebox.showerror("Error", "Please select a vendor to update")
            return
        
        name = self.vendor_name_entry.get().strip()
        phone = self.vendor_phone_entry.get().strip()
        email = self.vendor_email_entry.get().strip()
        address = self.vendor_address_text.get(1.0, tk.END).strip()
        
        if not name:
            messagebox.showerror("Error", "Vendor name is required")
            return
        
        query = """
            UPDATE vendors 
            SET name = ?, phone = ?, email = ?, address = ?
            WHERE id = ?
        """
        params = (name, phone, email, address, self.current_vendor_id)
        
        try:
            self.db.execute_query(query, params)
            messagebox.showinfo("Success", "Vendor updated successfully!")
            self.load_vendors()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to update vendor: {str(e)}")
            
    def delete_vendor(self):
        """Delete selected vendor"""
        if not self.current_vendor_id:
            messagebox.showerror("Error", "Please select a vendor to delete")
            return
        
        vendor_name = self.vendor_name_entry.get().strip()
        
        if not messagebox.askyesno("Confirm Delete", 
                                  f"Are you sure you want to delete '{vendor_name}'?\nAll transactions will also be deleted."):
            return
        
        # Delete transactions first (due to foreign key constraint)
        self.db.execute_query("DELETE FROM vendor_transactions WHERE vendor_id = ?", 
                            (self.current_vendor_id,))
        
        # Delete vendor
        self.db.execute_query("DELETE FROM vendors WHERE id = ?", 
                            (self.current_vendor_id,))
        
        messagebox.showinfo("Success", "Vendor deleted successfully!")
        self.clear_vendor_form()
        self.load_vendors()
        self.current_vendor_id = None
        
    def add_vendor_transaction(self):
        """Add transaction for selected vendor"""
        if not self.current_vendor_id:
            messagebox.showerror("Error", "Please select a vendor first")
            return
        
        # Get transaction date
        trans_date = self.vendor_trans_date_entry.get().strip()
        if not trans_date:
            messagebox.showerror("Error", "Transaction date is required")
            return
        
        try:
            # Validate date
            datetime.strptime(trans_date, '%Y-%m-%d')
        except ValueError:
            messagebox.showerror("Error", "Please enter date in YYYY-MM-DD format")
            return
        
        try:
            amount = float(self.vendor_trans_amount_entry.get().strip())
            if amount <= 0:
                raise ValueError("Amount must be positive")
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid amount")
            return
        
        trans_type = self.vendor_trans_type.get()
        description = self.vendor_trans_desc_entry.get().strip()
        
        # Insert transaction
        query = """
            INSERT INTO vendor_transactions (vendor_id, type, amount, description, date)
            VALUES (?, ?, ?, ?, ?)
        """
        params = (self.current_vendor_id, trans_type, amount, description, trans_date)
        
        try:
            self.db.execute_query(query, params)
            
            # Update vendor balance
            if trans_type == 'purchase':
                self.db.execute_query("""
                    UPDATE vendors 
                    SET balance = balance + ? 
                    WHERE id = ?
                """, (amount, self.current_vendor_id))
            else:  # payment
                self.db.execute_query("""
                    UPDATE vendors 
                    SET balance = balance - ? 
                    WHERE id = ?
                """, (amount, self.current_vendor_id))
            
            messagebox.showinfo("Success", "Transaction added successfully!")
            
            # Clear form and refresh
            self.vendor_trans_date_entry.delete(0, tk.END)
            self.vendor_trans_date_entry.insert(0, datetime.now().strftime('%Y-%m-%d'))
            self.vendor_trans_amount_entry.delete(0, tk.END)
            self.vendor_trans_desc_entry.delete(0, tk.END)
            
            # Update balance display
            vendor = self.db.fetch_one("SELECT balance FROM vendors WHERE id = ?", 
                                     (self.current_vendor_id,))
            if vendor:
                self.vendor_balance_label.config(text=f"PKR {vendor['balance']:,.2f}")
            
            self.load_vendors()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add transaction: {str(e)}")
            
    def view_vendor_transactions(self):
        """View all transactions for selected vendor"""
        if not self.current_vendor_id:
            messagebox.showerror("Error", "Please select a vendor first")
            return
        
        # Create transactions window
        trans_window = tk.Toplevel(self.window)
        trans_window.title("Vendor Transactions")
        trans_window.geometry("800x500")
        
        # Get vendor name
        vendor = self.db.fetch_one("SELECT name FROM vendors WHERE id = ?", 
                                 (self.current_vendor_id,))
        vendor_name = vendor['name'] if vendor else "Unknown"
        
        tk.Label(trans_window, text=f"Transactions for {vendor_name}", 
                font=("Arial", 14, "bold")).pack(pady=10)
        
        # Create treeview for transactions
        columns = ('Date', 'Type', 'Amount', 'Description')
        tree = ttk.Treeview(trans_window, columns=columns, show='headings', height=20)
        
        for col in columns:
            tree.heading(col, text=col)
            if col == 'Amount':
                tree.column(col, width=100)
            elif col == 'Type':
                tree.column(col, width=80)
            elif col == 'Date':
                tree.column(col, width=100)
            else:
                tree.column(col, width=150)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(trans_window, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Load transactions
        transactions = self.db.fetch_all("""
            SELECT date, type, amount, description 
            FROM vendor_transactions 
            WHERE vendor_id = ?
            ORDER BY date DESC
        """, (self.current_vendor_id,))
        
        for trans in transactions:
            tree.insert('', tk.END, values=(
                trans['date'],
                trans['type'].title(),
                f"PKR {trans['amount']:,.2f}",
                trans['description'] or ''
            ))
            
    def generate_vendor_statement(self):
        """Generate vendor statement"""
        if not self.current_vendor_id:
            messagebox.showerror("Error", "Please select a vendor first")
            return
        
        # Create date range dialog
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
        
        # Get vendor details
        vendor = self.db.fetch_one("SELECT * FROM vendors WHERE id = ?", 
                                 (self.current_vendor_id,))
        
        # Get transactions within date range
        transactions = self.db.fetch_all("""
            SELECT date, type, amount, description 
            FROM vendor_transactions 
            WHERE vendor_id = ? AND date BETWEEN ? AND ?
            ORDER BY date
        """, (self.current_vendor_id, start_date, end_date))
        
        # Prepare data for PDF
        from pdf.generator import PDFGenerator
        pdf_gen = PDFGenerator()
        
        vendor_info = {
            'name': vendor['name'],
            'phone': vendor['phone'],
            'email': vendor['email']
        }
        
        # Convert transactions to list of dicts
        trans_list = []
        for trans in transactions:
            trans_list.append({
                'date': trans['date'],
                'type': trans['type'],
                'amount': trans['amount'],
                'description': trans['description']
            })
        
        # Generate PDF
        try:
            filename = pdf_gen.generate_statement(
                f"Statement for {vendor['name']}",
                trans_list,
                vendor_info,
                start_date=start_date,
                end_date=end_date,
                total_balance=vendor['balance']
            )
            
            # Store the generated PDF path
            self.generated_pdf_path = filename
            
            messagebox.showinfo("Success", f"Statement generated successfully!\n\nFile: {os.path.basename(filename)}")
            
            # Ask to open file
            if messagebox.askyesno("Open File", "Do you want to open the PDF file?"):
                os.startfile(filename)
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate statement: {str(e)}")
    
    def generate_vendor_invoice(self):
        """Generate invoice for vendor"""
        if not self.current_vendor_id:
            messagebox.showerror("Error", "Please select a vendor first")
            return
        
        # Get vendor details
        vendor = self.db.fetch_one("SELECT name FROM vendors WHERE id = ?", 
                                 (self.current_vendor_id,))
        
        # Create a custom invoice dialog
        self._show_vendor_invoice_dialog(vendor['name'])
    
    def _show_vendor_invoice_dialog(self, vendor_name):
        """Show custom invoice dialog for vendor"""
        # Create a custom dialog window
        invoice_dialog = tk.Toplevel(self.window)
        invoice_dialog.title("Create Purchase Invoice")
        invoice_dialog.geometry("500x600")
        invoice_dialog.configure(bg='white')
        invoice_dialog.transient(self.window)
        invoice_dialog.grab_set()
        
        # Prevent dialog from minimizing
        invoice_dialog.protocol("WM_DELETE_WINDOW", lambda: None)
        
        tk.Label(invoice_dialog, text=f"Purchase Invoice for: {vendor_name}", 
                font=("Arial", 14, "bold"), bg='white').pack(pady=10)
        
        # Invoice number
        tk.Label(invoice_dialog, text="Invoice Number:", bg='white').pack()
        invoice_no_var = tk.StringVar(value=f"PUR-{datetime.now().strftime('%Y%m%d')}-001")
        invoice_no_entry = tk.Entry(invoice_dialog, textvariable=invoice_no_var, font=("Arial", 11), width=30)
        invoice_no_entry.pack(pady=5)
        
        # Date
        tk.Label(invoice_dialog, text="Date:", bg='white').pack()
        date_var = tk.StringVar(value=datetime.now().strftime('%Y-%m-%d'))
        date_entry = tk.Entry(invoice_dialog, textvariable=date_var, font=("Arial", 11), width=30)
        date_entry.pack(pady=5)
        
        # Items frame
        items_frame = tk.Frame(invoice_dialog, bg='white')
        items_frame.pack(pady=10, fill=tk.BOTH, expand=True)
        
        tk.Label(items_frame, text="Items:", font=("Arial", 12, "bold"), bg='white').pack()
        
        # Scrollable canvas for items
        canvas = tk.Canvas(items_frame, bg='white', height=200)
        scrollbar = tk.Scrollbar(items_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='white')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Store item entries
        self.item_entries = []
        
        def add_item_row():
            row_frame = tk.Frame(scrollable_frame, bg='white')
            row_frame.pack(pady=5, fill=tk.X)
            
            # Description
            desc_entry = tk.Entry(row_frame, width=30, font=("Arial", 10))
            desc_entry.pack(side=tk.LEFT, padx=5)
            desc_entry.insert(0, "Item description")
            
            # Quantity
            qty_entry = tk.Entry(row_frame, width=8, font=("Arial", 10))
            qty_entry.pack(side=tk.LEFT, padx=5)
            qty_entry.insert(0, "1")
            
            # Price
            price_entry = tk.Entry(row_frame, width=10, font=("Arial", 10))
            price_entry.pack(side=tk.LEFT, padx=5)
            price_entry.insert(0, "0.00")
            
            # Remove button
            remove_btn = tk.Button(row_frame, text="❌", command=lambda: remove_item_row(row_frame),
                                 bg='white', fg='red', font=("Arial", 8), width=3)
            remove_btn.pack(side=tk.LEFT, padx=5)
            
            self.item_entries.append({
                'frame': row_frame,
                'desc': desc_entry,
                'qty': qty_entry,
                'price': price_entry
            })
        
        def remove_item_row(row_frame):
            for i, item in enumerate(self.item_entries):
                if item['frame'] == row_frame:
                    self.item_entries.pop(i)
                    row_frame.destroy()
                    break
        
        # Add first item row
        add_item_row()
        
        # Add Item button
        add_item_btn = tk.Button(items_frame, text="➕ Add Item", command=add_item_row,
                               bg='#3498DB', fg='white', font=("Arial", 9))
        add_item_btn.pack(pady=5)
        
        def generate_invoice():
            # Validate invoice number
            invoice_no = invoice_no_var.get().strip()
            if not invoice_no:
                messagebox.showerror("Error", "Invoice number is required")
                return
            
            # Collect items
            items = []
            total_amount = 0
            
            for i, item in enumerate(self.item_entries):
                desc = item['desc'].get().strip()
                qty_str = item['qty'].get().strip()
                price_str = item['price'].get().strip()
                
                if desc and desc != "Item description":
                    try:
                        qty = int(qty_str) if qty_str else 1
                        price = float(price_str) if price_str else 0.0
                        item_total = qty * price
                        
                        items.append({
                            'description': desc,
                            'quantity': qty,
                            'price': price,
                            'total': item_total
                        })
                        total_amount += item_total
                    except ValueError:
                        messagebox.showerror("Error", f"Invalid quantity or price in item {i+1}")
                        return
            
            if not items:
                messagebox.showerror("Error", "Please add at least one item")
                return
            
            # Generate PDF
            from pdf.generator import PDFGenerator
            pdf_gen = PDFGenerator()
            
            try:
                filename = pdf_gen.generate_invoice(
                    vendor_name,
                    items,
                    total_amount,
                    invoice_no,
                    date_var.get()
                )
                
                # Store the generated PDF path
                self.generated_pdf_path = filename
                
                messagebox.showinfo("Success", 
                                  f"Purchase Invoice generated!\n\n"
                                  f"Invoice No: {invoice_no}\n"
                                  f"Total Amount: PKR {total_amount:,.2f}\n"
                                  f"File: {os.path.basename(filename)}")
                
                invoice_dialog.destroy()
                
                # Ask to open file
                if messagebox.askyesno("Open File", "Do you want to open the PDF file?"):
                    os.startfile(filename)
                    
            except Exception as e:
                messagebox.showerror("Error", f"Failed to generate invoice: {str(e)}")
        
        # Buttons frame
        button_frame = tk.Frame(invoice_dialog, bg='white')
        button_frame.pack(pady=20)
        
        tk.Button(button_frame, text="Generate Invoice", command=generate_invoice,
                 bg='#27AE60', fg='white', font=("Arial", 11), width=15).pack(side=tk.LEFT, padx=10)
        
        tk.Button(button_frame, text="Cancel", command=invoice_dialog.destroy,
                 bg='#95A5A6', fg='white', font=("Arial", 11), width=15).pack(side=tk.LEFT, padx=10)
   
    def send_vendor_whatsapp(self):
        """Send WhatsApp message to vendor"""
        if not self.current_vendor_id:
            messagebox.showerror("Error", "Please select a vendor first")
            return
        
        # Get vendor details
        vendor = self.db.fetch_one("SELECT * FROM vendors WHERE id = ?", 
                                 (self.current_vendor_id,))
        
        if not vendor['phone']:
            messagebox.showerror("Error", "Vendor phone number is required")
            return
        
        # Check if we have a generated PDF
        pdf_path = None
        if hasattr(self, 'generated_pdf_path') and self.generated_pdf_path and os.path.exists(self.generated_pdf_path):
            pdf_path = self.generated_pdf_path
        
        # Open WhatsApp manager
        try:
            # Import here to avoid circular imports
            from ui.whatsapp import WhatsAppManager
            whatsapp = WhatsAppManager(self.window, self.db)
        except ImportError:
            # Fallback: Direct WhatsApp Web opening
            self.open_whatsapp_direct(vendor, pdf_path)
    
    def open_whatsapp_direct(self, vendor, pdf_path=None):
        """Open WhatsApp Web directly"""
        # Format phone number
        phone = vendor['phone'].replace(' ', '').replace('-', '').replace('+', '')
        if phone.startswith('0'):
            phone = phone[1:]
        
        # Create WhatsApp Web URL
        message = f"Hello {vendor['name']},\n\nYour current balance is PKR {vendor['balance']:,.2f}.\n\nThank you for your business!"
        encoded_message = urllib.parse.quote(message)
        url = f"https://web.whatsapp.com/send?phone=+92{phone}&text={encoded_message}"
        
        # Open in browser
        webbrowser.open(url)
        
        if pdf_path:
            messagebox.showinfo("PDF Attachment", 
                              f"Message sent to WhatsApp Web.\n\n"
                              f"To attach PDF:\n"
                              f"1. Wait for WhatsApp Web to load\n"
                              f"2. Click the attachment icon (📎)\n"
                              f"3. Select 'Document'\n"
                              f"4. Choose: {pdf_path}\n"
                              f"5. Click send")
        else:
            messagebox.showinfo("Success", "WhatsApp Web opened. Please send the message manually.")