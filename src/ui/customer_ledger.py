import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
import os
import webbrowser
import urllib.parse

class CustomerLedger:
    def __init__(self, parent, db):
        self.parent = parent
        self.db = db
        self.setup_ui()
        self.load_customers()
        self.generated_pdf_path = None
        
    def setup_ui(self):
        """Setup customer ledger UI"""
        self.window = tk.Toplevel(self.parent)
        self.window.title("Customer Ledger")
        self.window.geometry("1200x700")
        self.window.configure(bg='white')
        
        # Title
        title_label = tk.Label(self.window, text="Customer Management", 
                              font=("Arial", 18, "bold"), bg='white', fg='#2C3E50')
        title_label.pack(pady=(20, 10))
        
        # Main container
        main_container = tk.Frame(self.window, bg='white')
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Left panel - Customer list
        left_panel = tk.Frame(main_container, bg='white')
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Customer list title
        tk.Label(left_panel, text="Customers", font=("Arial", 14, "bold"), 
                bg='white', fg='#34495E').pack(anchor='w', pady=(0, 10))
        
        # Search frame
        search_frame = tk.Frame(left_panel, bg='white')
        search_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(search_frame, text="Search:", bg='white', fg='#34495E').pack(side=tk.LEFT)
        self.search_entry = tk.Entry(search_frame, width=30, font=("Arial", 11))
        self.search_entry.pack(side=tk.LEFT, padx=10)
        
        tk.Button(search_frame, text="Search", command=self.search_customers,
                 bg='#3498DB', fg='white', font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        
        tk.Button(search_frame, text="Show All", command=self.load_customers,
                 bg='#95A5A6', fg='white', font=("Arial", 10)).pack(side=tk.LEFT)
        
        # Customer treeview
        tree_frame = tk.Frame(left_panel, bg='white')
        tree_frame.pack(fill=tk.BOTH, expand=True)
        
        columns = ('ID', 'Name', 'Phone', 'Balance')
        self.customer_tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
        
        # Define headings
        for col in columns:
            self.customer_tree.heading(col, text=col)
            if col == 'ID':
                self.customer_tree.column(col, width=50)
            elif col == 'Balance':
                self.customer_tree.column(col, width=120)
            else:
                self.customer_tree.column(col, width=150)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.customer_tree.yview)
        self.customer_tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.customer_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Bind selection
        self.customer_tree.bind('<<TreeviewSelect>>', self.on_customer_select)
        
        # Right panel - Customer details and transactions
        right_panel = tk.Frame(main_container, bg='white', width=400)
        right_panel.pack(side=tk.RIGHT, fill=tk.Y, padx=(20, 0))
        right_panel.pack_propagate(False)
        
        # Customer details frame
        details_frame = tk.Frame(right_panel, bg='white', relief=tk.RAISED, bd=2)
        details_frame.pack(fill=tk.X, pady=(0, 20))
        
        tk.Label(details_frame, text="Customer Details", font=("Arial", 12, "bold"), 
                bg='white', fg='#34495E').pack(pady=10)
        
        # Details form
        form_frame = tk.Frame(details_frame, bg='white')
        form_frame.pack(padx=20, pady=10)
        
        # Name
        tk.Label(form_frame, text="Name:", bg='white', fg='#34495E').grid(row=0, column=0, sticky='w', pady=5)
        self.cust_name_entry = tk.Entry(form_frame, width=25, font=("Arial", 11))
        self.cust_name_entry.grid(row=0, column=1, pady=5, padx=(10, 0))
        
        # Phone
        tk.Label(form_frame, text="Phone:", bg='white', fg='#34495E').grid(row=1, column=0, sticky='w', pady=5)
        self.cust_phone_entry = tk.Entry(form_frame, width=25, font=("Arial", 11))
        self.cust_phone_entry.grid(row=1, column=1, pady=5, padx=(10, 0))
        
        # Email
        tk.Label(form_frame, text="Email:", bg='white', fg='#34495E').grid(row=2, column=0, sticky='w', pady=5)
        self.cust_email_entry = tk.Entry(form_frame, width=25, font=("Arial", 11))
        self.cust_email_entry.grid(row=2, column=1, pady=5, padx=(10, 0))
        
        # Address
        tk.Label(form_frame, text="Address:", bg='white', fg='#34495E').grid(row=3, column=0, sticky='nw', pady=5)
        self.cust_address_text = tk.Text(form_frame, width=25, height=3, font=("Arial", 11))
        self.cust_address_text.grid(row=3, column=1, pady=5, padx=(10, 0))
        
        # Balance
        tk.Label(form_frame, text="Balance:", bg='white', fg='#34495E').grid(row=4, column=0, sticky='w', pady=5)
        self.cust_balance_label = tk.Label(form_frame, text="PKR 0.00", font=("Arial", 11, "bold"), 
                                          bg='white', fg='#2C3E50')
        self.cust_balance_label.grid(row=4, column=1, pady=5, padx=(10, 0), sticky='w')
        
        # Customer action buttons
        cust_button_frame = tk.Frame(details_frame, bg='white')
        cust_button_frame.pack(pady=10)
        
        tk.Button(cust_button_frame, text="Add Customer", command=self.add_customer,
                 bg='#27AE60', fg='white', font=("Arial", 10), width=15).pack(side=tk.LEFT, padx=5)
        
        tk.Button(cust_button_frame, text="Update Customer", command=self.update_customer,
                 bg='#3498DB', fg='white', font=("Arial", 10), width=15).pack(side=tk.LEFT, padx=5)
        
        tk.Button(cust_button_frame, text="Clear Form", command=self.clear_customer_form,
                 bg='#95A5A6', fg='white', font=("Arial", 10), width=15).pack(side=tk.LEFT, padx=5)
        
        # Transactions frame
        trans_frame = tk.Frame(right_panel, bg='white', relief=tk.RAISED, bd=2)
        trans_frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(trans_frame, text="Add Transaction", font=("Arial", 12, "bold"), 
                bg='white', fg='#34495E').pack(pady=10)
        
        # Transaction type selection
        type_frame = tk.Frame(trans_frame, bg='white')
        type_frame.pack(fill=tk.X, padx=20, pady=(0, 10))
        
        self.trans_type = tk.StringVar(value="sale")
        
        tk.Radiobutton(type_frame, text="Sale", variable=self.trans_type, value="sale",
                      bg='white', fg='#34495E').pack(side=tk.LEFT, padx=10)
        tk.Radiobutton(type_frame, text="Payment", variable=self.trans_type, value="payment",
                      bg='white', fg='#34495E').pack(side=tk.LEFT, padx=10)
        
        # Date
        tk.Label(trans_frame, text="Date (YYYY-MM-DD):", bg='white', fg='#34495E').pack(anchor='w', padx=20, pady=(5, 0))
        self.trans_date_entry = tk.Entry(trans_frame, width=25, font=("Arial", 11))
        self.trans_date_entry.insert(0, datetime.now().strftime('%Y-%m-%d'))
        self.trans_date_entry.pack(padx=20, pady=5, fill=tk.X)
        
        # Amount
        tk.Label(trans_frame, text="Amount (PKR):", bg='white', fg='#34495E').pack(anchor='w', padx=20, pady=(10, 0))
        self.trans_amount_entry = tk.Entry(trans_frame, width=25, font=("Arial", 11))
        self.trans_amount_entry.pack(padx=20, pady=5, fill=tk.X)
        
        # Description
        tk.Label(trans_frame, text="Description:", bg='white', fg='#34495E').pack(anchor='w', padx=20, pady=(10, 0))
        self.trans_desc_entry = tk.Entry(trans_frame, width=25, font=("Arial", 11))
        self.trans_desc_entry.pack(padx=20, pady=5, fill=tk.X)
        
        # Invoice number (for sales)
        tk.Label(trans_frame, text="Invoice No (optional):", bg='white', fg='#34495E').pack(anchor='w', padx=20, pady=(10, 0))
        self.invoice_entry = tk.Entry(trans_frame, width=25, font=("Arial", 11))
        self.invoice_entry.pack(padx=20, pady=5, fill=tk.X)
        
        # Transaction buttons
        trans_button_frame = tk.Frame(trans_frame, bg='white')
        trans_button_frame.pack(pady=20)
        
        tk.Button(trans_button_frame, text="Add Transaction", command=self.add_transaction,
                 bg='#9B59B6', fg='white', font=("Arial", 10), width=15).pack(side=tk.LEFT, padx=5)
        
        tk.Button(trans_button_frame, text="Generate Statement", command=self.generate_statement,
                 bg='#E74C3C', fg='white', font=("Arial", 10), width=15).pack(side=tk.LEFT, padx=5)
        
        # Bottom panel - Customer actions
        bottom_panel = tk.Frame(self.window, bg='white')
        bottom_panel.pack(fill=tk.X, padx=20, pady=20)
        
        tk.Button(bottom_panel, text="Delete Customer", command=self.delete_customer,
                 bg='#E74C3C', fg='white', font=("Arial", 11)).pack(side=tk.LEFT, padx=5)
        
        tk.Button(bottom_panel, text="View Transactions", command=self.view_transactions,
                 bg='#3498DB', fg='white', font=("Arial", 11)).pack(side=tk.LEFT, padx=5)
        
        tk.Button(bottom_panel, text="Send WhatsApp", command=self.send_whatsapp,
                 bg='#2ECC71', fg='white', font=("Arial", 11)).pack(side=tk.LEFT, padx=5)
        
        tk.Button(bottom_panel, text="Generate Invoice", command=self.generate_invoice,
                 bg='#F39C12', fg='white', font=("Arial", 11)).pack(side=tk.LEFT, padx=5)
        
        # Initialize current customer
        self.current_customer_id = None
        
    def load_customers(self, search_term=None):
        """Load customers into treeview"""
        for item in self.customer_tree.get_children():
            self.customer_tree.delete(item)
        
        if search_term:
            query = """
                SELECT id, name, phone, balance 
                FROM customers 
                WHERE name LIKE ? OR phone LIKE ?
                ORDER BY name
            """
            params = (f'%{search_term}%', f'%{search_term}%')
        else:
            query = """
                SELECT id, name, phone, balance 
                FROM customers 
                ORDER BY name
            """
            params = ()
        
        customers = self.db.fetch_all(query, params)
        
        for customer in customers:
            balance = customer['balance']
            tags = ()
            if balance > 0:
                tags = ('positive_balance',)
            elif balance < 0:
                tags = ('negative_balance',)
            
            self.customer_tree.insert('', tk.END, values=(
                customer['id'],
                customer['name'],
                customer['phone'] or '',
                f"PKR {balance:,.2f}"
            ), tags=tags)
        
        # Configure tags
        self.customer_tree.tag_configure('positive_balance', background='#D5F4E6')
        self.customer_tree.tag_configure('negative_balance', background='#FADBD8')
        
    def search_customers(self):
        """Search customers by name or phone"""
        search_term = self.search_entry.get().strip()
        if search_term:
            self.load_customers(search_term)
        else:
            self.load_customers()
        
    def on_customer_select(self, event):
        """Load selected customer details"""
        selection = self.customer_tree.selection()
        if selection:
            item = self.customer_tree.item(selection[0])
            customer_id = item['values'][0]
            
            # Get customer details
            customer = self.db.fetch_one("""
                SELECT * FROM customers WHERE id = ?
            """, (customer_id,))
            
            if customer:
                self.current_customer_id = customer_id
                self.load_customer_details(customer)
                
    def load_customer_details(self, customer):
        """Load customer details into form"""
        self.clear_customer_form()
        
        self.cust_name_entry.insert(0, customer['name'])
        if customer['phone']:
            self.cust_phone_entry.insert(0, customer['phone'])
        if customer['email']:
            self.cust_email_entry.insert(0, customer['email'])
        if customer['address']:
            self.cust_address_text.delete(1.0, tk.END)
            self.cust_address_text.insert(1.0, customer['address'])
        
        self.cust_balance_label.config(text=f"PKR {customer['balance']:,.2f}")
        
    def clear_customer_form(self):
        """Clear customer form"""
        self.cust_name_entry.delete(0, tk.END)
        self.cust_phone_entry.delete(0, tk.END)
        self.cust_email_entry.delete(0, tk.END)
        self.cust_address_text.delete(1.0, tk.END)
        self.cust_balance_label.config(text="PKR 0.00")
        self.trans_date_entry.delete(0, tk.END)
        self.trans_date_entry.insert(0, datetime.now().strftime('%Y-%m-%d'))
        self.trans_amount_entry.delete(0, tk.END)
        self.trans_desc_entry.delete(0, tk.END)
        self.invoice_entry.delete(0, tk.END)
        
    def add_customer(self):
        """Add new customer"""
        name = self.cust_name_entry.get().strip()
        phone = self.cust_phone_entry.get().strip()
        email = self.cust_email_entry.get().strip()
        address = self.cust_address_text.get(1.0, tk.END).strip()
        
        if not name:
            messagebox.showerror("Error", "Customer name is required")
            return
        
        query = """
            INSERT INTO customers (name, phone, email, address)
            VALUES (?, ?, ?, ?)
        """
        params = (name, phone, email, address)
        
        try:
            self.db.execute_query(query, params)
            messagebox.showinfo("Success", "Customer added successfully!")
            self.clear_customer_form()
            self.load_customers()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add customer: {str(e)}")
            
    def update_customer(self):
        """Update selected customer"""
        if not self.current_customer_id:
            messagebox.showerror("Error", "Please select a customer to update")
            return
        
        name = self.cust_name_entry.get().strip()
        phone = self.cust_phone_entry.get().strip()
        email = self.cust_email_entry.get().strip()
        address = self.cust_address_text.get(1.0, tk.END).strip()
        
        if not name:
            messagebox.showerror("Error", "Customer name is required")
            return
        
        query = """
            UPDATE customers 
            SET name = ?, phone = ?, email = ?, address = ?
            WHERE id = ?
        """
        params = (name, phone, email, address, self.current_customer_id)
        
        try:
            self.db.execute_query(query, params)
            messagebox.showinfo("Success", "Customer updated successfully!")
            self.load_customers()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to update customer: {str(e)}")
            
    def delete_customer(self):
        """Delete selected customer"""
        if not self.current_customer_id:
            messagebox.showerror("Error", "Please select a customer to delete")
            return
        
        customer_name = self.cust_name_entry.get().strip()
        
        if not messagebox.askyesno("Confirm Delete", 
                                  f"Are you sure you want to delete '{customer_name}'?\nAll transactions will also be deleted."):
            return
        
        # Delete transactions first (due to foreign key constraint)
        self.db.execute_query("DELETE FROM customer_transactions WHERE customer_id = ?", 
                            (self.current_customer_id,))
        
        # Delete customer
        self.db.execute_query("DELETE FROM customers WHERE id = ?", 
                            (self.current_customer_id,))
        
        messagebox.showinfo("Success", "Customer deleted successfully!")
        self.clear_customer_form()
        self.load_customers()
        self.current_customer_id = None
        
    def add_transaction(self):
        """Add transaction for selected customer with proper balance calculation"""
        if not self.current_customer_id:
            messagebox.showerror("Error", "Please select a customer first")
            return
        
        # Get transaction date
        trans_date = self.trans_date_entry.get().strip()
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
            amount = float(self.trans_amount_entry.get().strip())
            if amount <= 0:
                raise ValueError("Amount must be positive")
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid amount")
            return
        
        trans_type = self.trans_type.get()
        description = self.trans_desc_entry.get().strip()
        invoice_no = self.invoice_entry.get().strip()
        
        # Get current balance before transaction
        current_balance_query = """
            SELECT balance FROM customers WHERE id = ?
        """
        current_balance_result = self.db.fetch_one(current_balance_query, (self.current_customer_id,))
        old_balance = current_balance_result['balance'] if current_balance_result else 0
        
        # Calculate new balance
        if trans_type == 'sale':
            new_balance = old_balance + amount
        else:  # payment
            new_balance = old_balance - amount
        
        # Insert transaction
        query = """
            INSERT INTO customer_transactions (customer_id, type, amount, description, invoice_no, date)
            VALUES (?, ?, ?, ?, ?, ?)
        """
        params = (self.current_customer_id, trans_type, amount, description, invoice_no, trans_date)
        
        try:
            self.db.execute_query(query, params)
            
            # Update customer balance
            update_query = """
                UPDATE customers 
                SET balance = ? 
                WHERE id = ?
            """
            self.db.execute_query(update_query, (new_balance, self.current_customer_id))
            
            messagebox.showinfo("Success", 
                              f"Transaction added successfully!\n\n"
                              f"Previous Balance: PKR {old_balance:,.2f}\n"
                              f"Transaction Amount: PKR {amount:,.2f}\n"
                              f"New Balance: PKR {new_balance:,.2f}")
            
            # Clear form and refresh
            self.trans_date_entry.delete(0, tk.END)
            self.trans_date_entry.insert(0, datetime.now().strftime('%Y-%m-%d'))
            self.trans_amount_entry.delete(0, tk.END)
            self.trans_desc_entry.delete(0, tk.END)
            self.invoice_entry.delete(0, tk.END)
            
            # Update balance display
            self.cust_balance_label.config(text=f"PKR {new_balance:,.2f}")
            
            self.load_customers()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add transaction: {str(e)}")
            
    def view_transactions(self):
        """View all transactions for selected customer with running balance"""
        if not self.current_customer_id:
            messagebox.showerror("Error", "Please select a customer first")
            return
        
        # Create transactions window
        trans_window = tk.Toplevel(self.window)
        trans_window.title("Customer Transactions")
        trans_window.geometry("1000x500")
        
        # Get customer name
        customer = self.db.fetch_one("SELECT name FROM customers WHERE id = ?", 
                                   (self.current_customer_id,))
        customer_name = customer['name'] if customer else "Unknown"
        
        tk.Label(trans_window, text=f"Transactions for {customer_name}", 
                font=("Arial", 14, "bold")).pack(pady=10)
        
        # Create treeview for transactions
        columns = ('Date', 'Type', 'Description', 'Invoice No', 'Amount', 'Balance')
        tree = ttk.Treeview(trans_window, columns=columns, show='headings', height=20)
        
        # Define headings
        for col in columns:
            tree.heading(col, text=col)
            if col in ['Amount', 'Balance']:
                tree.column(col, width=100)
            elif col == 'Type':
                tree.column(col, width=80)
            elif col == 'Date':
                tree.column(col, width=100)
            elif col == 'Invoice No':
                tree.column(col, width=100)
            else:
                tree.column(col, width=150)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(trans_window, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Load transactions with running balance
        transactions = self.db.get_customer_transactions_with_balance(self.current_customer_id)
        
        running_balance = 0
        for trans in transactions:
            # Calculate running balance
            if trans['type'] == 'sale':
                running_balance += trans['amount']
            else:  # payment
                running_balance -= trans['amount']
            
            tree.insert('', tk.END, values=(
                trans['date'],
                trans['type'].title(),
                trans['description'] or '',
                trans['invoice_no'] or '',
                f"PKR {trans['amount']:,.2f}",
                f"PKR {trans['balance']:,.2f}"  # Show the balance from query
            ))
            
    def generate_statement(self):
        """Generate customer statement with proper balance calculation"""
        if not self.current_customer_id:
            messagebox.showerror("Error", "Please select a customer first")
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
        
        # Get customer details
        customer = self.db.fetch_one("SELECT * FROM customers WHERE id = ?", 
                                   (self.current_customer_id,))
        
        # Get opening balance before start date
        opening_balance = self.db.get_customer_opening_balance(self.current_customer_id, start_date)
        
        # Get transactions within date range with running balance
        query = """
            SELECT date, type, amount, description, invoice_no
            FROM customer_transactions 
            WHERE customer_id = ? AND date BETWEEN ? AND ?
            ORDER BY date, id
        """
        transactions = self.db.fetch_all(query, (self.current_customer_id, start_date, end_date))
        
        # Prepare data for PDF
        from pdf.generator import PDFGenerator
        pdf_gen = PDFGenerator()
        
        customer_info = {
            'name': customer['name'],
            'phone': customer['phone'],
            'email': customer['email']
        }
        
        # Convert transactions to list of dicts
        trans_list = []
        running_balance = opening_balance
        
        for trans in transactions:
            if trans['type'] == 'sale':
                sales_amount = trans['amount']
                payment_amount = 0
                running_balance += trans['amount']
            else:  # payment
                sales_amount = 0
                payment_amount = trans['amount']
                running_balance -= trans['amount']
            
            trans_list.append({
                'date': trans['date'],
                'type': trans['type'],
                'sales_amount': sales_amount,
                'payment_amount': payment_amount,
                'description': trans['description'],
                'invoice_no': trans['invoice_no'],
                'balance': running_balance
            })
        
        # Generate PDF with proper balance calculation
        try:
            filename = pdf_gen.generate_statement_with_running_balance(
                f"Statement for {customer['name']}",
                trans_list,
                customer_info,
                start_date=start_date,
                end_date=end_date,
                opening_balance=opening_balance,
                closing_balance=running_balance
            )
            
            # Store the generated PDF path
            self.generated_pdf_path = filename
            
            messagebox.showinfo("Success", f"Statement generated successfully!\n\nFile: {os.path.basename(filename)}")
            
            # Ask to open file
            if messagebox.askyesno("Open File", "Do you want to open the PDF file?"):
                os.startfile(filename)
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate statement: {str(e)}")
    
    def generate_invoice(self):
        """Generate invoice for customer"""
        if not self.current_customer_id:
            messagebox.showerror("Error", "Please select a customer first")
            return
        
        # Get customer details
        customer = self.db.fetch_one("SELECT name FROM customers WHERE id = ?", 
                                   (self.current_customer_id,))
        
        # Create a custom invoice dialog
        self._show_invoice_dialog(customer['name'])
    
    def _show_invoice_dialog(self, customer_name):
        """Show custom invoice dialog to avoid minimization issue"""
        # Create a custom dialog window
        invoice_dialog = tk.Toplevel(self.window)
        invoice_dialog.title("Create Invoice")
        invoice_dialog.geometry("500x600")
        invoice_dialog.configure(bg='white')
        invoice_dialog.transient(self.window)
        invoice_dialog.grab_set()
        
        # Prevent dialog from minimizing
        invoice_dialog.protocol("WM_DELETE_WINDOW", lambda: None)
        
        tk.Label(invoice_dialog, text=f"Invoice for: {customer_name}", 
                font=("Arial", 14, "bold"), bg='white').pack(pady=10)
        
        # Invoice number
        tk.Label(invoice_dialog, text="Invoice Number:", bg='white').pack()
        invoice_no_var = tk.StringVar(value=f"INV-{datetime.now().strftime('%Y%m%d')}-001")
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
                    customer_name,
                    items,
                    total_amount,
                    invoice_no,
                    date_var.get()
                )
                
                # Store the generated PDF path
                self.generated_pdf_path = filename
                
                messagebox.showinfo("Success", 
                                  f"Invoice generated!\n\n"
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
            
    def send_whatsapp(self):
        """Send WhatsApp message to customer"""
        if not self.current_customer_id:
            messagebox.showerror("Error", "Please select a customer first")
            return
        
        # Get customer details
        customer = self.db.fetch_one("SELECT * FROM customers WHERE id = ?", 
                                   (self.current_customer_id,))
        
        if not customer['phone']:
            messagebox.showerror("Error", "Customer phone number is required")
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
            self.open_whatsapp_direct(customer, pdf_path)
    
    def open_whatsapp_direct(self, customer, pdf_path=None):
        """Open WhatsApp Web directly"""
        # Format phone number
        phone = customer['phone'].replace(' ', '').replace('-', '').replace('+', '')
        if phone.startswith('0'):
            phone = phone[1:]
        
        # Create WhatsApp Web URL
        message = f"Hello {customer['name']},\n\nYour current balance is PKR {customer['balance']:,.2f}.\n\nThank you for your business!"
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