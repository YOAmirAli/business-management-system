import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import datetime, date, timedelta
import os

class ExpenseManager:
    def __init__(self, parent, db):
        self.parent = parent
        self.db = db
        self.setup_ui()
        self.load_expenses()
        
    def setup_ui(self):
        """Setup expense management UI"""
        self.window = tk.Toplevel(self.parent)
        self.window.title("Expense Management")
        self.window.geometry("1000x600")
        self.window.configure(bg='white')
        
        # Title
        title_label = tk.Label(self.window, text="💰 Expense Tracking", 
                              font=("Arial", 18, "bold"), bg='white', fg='#2C3E50')
        title_label.pack(pady=(20, 10))
        
        # Main container
        main_container = tk.Frame(self.window, bg='white')
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Left panel - Expense form
        left_panel = tk.Frame(main_container, bg='white', width=300)
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 20))
        left_panel.pack_propagate(False)
        
        tk.Label(left_panel, text="Add Expense", font=("Arial", 14, "bold"), 
                bg='white', fg='#34495E').pack(pady=(0, 20))
        
        # Expense form
        form_frame = tk.Frame(left_panel, bg='white')
        form_frame.pack(fill=tk.X)
        
        # Category
        tk.Label(form_frame, text="Category:", bg='white', fg='#34495E').grid(row=0, column=0, sticky='w', pady=10)
        self.category_entry = tk.Entry(form_frame, width=25, font=("Arial", 11))
        self.category_entry.grid(row=0, column=1, pady=10, padx=(10, 0))
        
        # Date
        tk.Label(form_frame, text="Date (YYYY-MM-DD):", bg='white', fg='#34495E').grid(row=1, column=0, sticky='w', pady=10)
        self.date_entry = tk.Entry(form_frame, width=25, font=("Arial", 11))
        self.date_entry.insert(0, date.today().strftime('%Y-%m-%d'))
        self.date_entry.grid(row=1, column=1, pady=10, padx=(10, 0))
        
        # Amount
        tk.Label(form_frame, text="Amount (PKR):", bg='white', fg='#34495E').grid(row=2, column=0, sticky='w', pady=10)
        self.amount_entry = tk.Entry(form_frame, width=25, font=("Arial", 11))
        self.amount_entry.grid(row=2, column=1, pady=10, padx=(10, 0))
        
        # Description
        tk.Label(form_frame, text="Description:", bg='white', fg='#34495E').grid(row=3, column=0, sticky='nw', pady=10)
        self.desc_text = tk.Text(form_frame, width=25, height=4, font=("Arial", 11))
        self.desc_text.grid(row=3, column=1, pady=10, padx=(10, 0))
        
        # Form buttons
        button_frame = tk.Frame(left_panel, bg='white')
        button_frame.pack(pady=20)
        
        tk.Button(button_frame, text="Add Expense", command=self.add_expense,
                 bg='#27AE60', fg='white', font=("Arial", 11), width=15).pack(pady=5)
        
        tk.Button(button_frame, text="Clear Form", command=self.clear_form,
                 bg='#95A5A6', fg='white', font=("Arial", 11), width=15).pack(pady=5)
        
        # Report button
        tk.Button(left_panel, text="Generate Date Range Report", 
                 command=self.generate_date_range_report,
                 bg='#9B59B6', fg='white', font=("Arial", 11), width=20).pack(pady=20)
        
        # Right panel - Expense list
        right_panel = tk.Frame(main_container, bg='white')
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Filter frame
        filter_frame = tk.Frame(right_panel, bg='white')
        filter_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(filter_frame, text="Filter by Category:", bg='white', fg='#34495E').pack(side=tk.LEFT)
        
        self.category_filter_var = tk.StringVar()
        self.category_filter_entry = tk.Entry(filter_frame, textvariable=self.category_filter_var, 
                                            width=20, font=("Arial", 11))
        self.category_filter_entry.pack(side=tk.LEFT, padx=10)
        self.category_filter_entry.bind('<KeyRelease>', self.filter_by_category)
        
        # Clear filter button
        tk.Button(filter_frame, text="Clear Filter", command=self.clear_filter,
                 bg='#95A5A6', fg='white', font=("Arial", 9)).pack(side=tk.LEFT, padx=10)
        
        # Refresh button
        tk.Button(filter_frame, text="Refresh", command=self.refresh_data,
                 bg='#3498DB', fg='white', font=("Arial", 9)).pack(side=tk.LEFT, padx=10)
        
        # Expense treeview
        tree_frame = tk.Frame(right_panel, bg='white')
        tree_frame.pack(fill=tk.BOTH, expand=True)
        
        columns = ('ID', 'Date', 'Category', 'Description', 'Amount')
        self.expense_tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=20)
        
        # Define headings
        for col in columns:
            self.expense_tree.heading(col, text=col)
            if col == 'ID':
                self.expense_tree.column(col, width=50)
            elif col == 'Amount':
                self.expense_tree.column(col, width=100)
            elif col == 'Date':
                self.expense_tree.column(col, width=100)
            elif col == 'Category':
                self.expense_tree.column(col, width=120)
            else:
                self.expense_tree.column(col, width=200)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.expense_tree.yview)
        self.expense_tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.expense_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Bind selection
        self.expense_tree.bind('<<TreeviewSelect>>', self.on_expense_select)
        
        # Action buttons
        action_frame = tk.Frame(right_panel, bg='white')
        action_frame.pack(fill=tk.X, pady=10)
        
        tk.Button(action_frame, text="Delete Selected", command=self.delete_expense,
                 bg='#E74C3C', fg='white', font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        
        tk.Button(action_frame, text="Edit Selected", command=self.edit_expense_dialog,
                 bg='#3498DB', fg='white', font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        
        # Status label
        self.status_label = tk.Label(right_panel, text="Total Expenses: 0", 
                                    bg='white', fg='#7F8C8D', font=("Arial", 9))
        self.status_label.pack(pady=5)
        
        # Initialize
        self.current_expense_id = None
        
    def refresh_data(self):
        """Refresh all data"""
        self.load_expenses()
        
    def load_expenses(self, category_filter=None):
        """Load expenses into treeview"""
        for item in self.expense_tree.get_children():
            self.expense_tree.delete(item)
        
        if category_filter:
            query = """
                SELECT id, date, category, description, amount 
                FROM expenses 
                WHERE category LIKE ?
                ORDER BY date DESC
            """
            params = (f'%{category_filter}%',)
        else:
            query = """
                SELECT id, date, category, description, amount 
                FROM expenses 
                ORDER BY date DESC
                LIMIT 100
            """
            params = ()
        
        expenses = self.db.fetch_all(query, params)
        
        total_amount = 0
        for expense in expenses:
            total_amount += expense['amount']
            self.expense_tree.insert('', tk.END, values=(
                expense['id'],
                expense['date'],
                expense['category'],
                expense['description'] or '',
                f"PKR {expense['amount']:,.2f}"
            ))
        
        # Update status
        self.status_label.config(text=f"Total Expenses: {len(expenses)} | Total Amount: PKR {total_amount:,.2f}")
            
    def filter_by_category(self, event=None):
        """Filter expenses by category"""
        category_filter = self.category_filter_var.get().strip()
        if category_filter:
            self.load_expenses(category_filter=category_filter)
        else:
            self.load_expenses()
            
    def clear_filter(self):
        """Clear all filters"""
        self.category_filter_var.set('')
        self.load_expenses()
        
    def on_expense_select(self, event):
        """Load selected expense into form"""
        selection = self.expense_tree.selection()
        if selection:
            item = self.expense_tree.item(selection[0])
            expense_id = item['values'][0]
            self.current_expense_id = expense_id
            
    def clear_form(self):
        """Clear form fields"""
        self.category_entry.delete(0, tk.END)
        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(0, date.today().strftime('%Y-%m-%d'))
        self.amount_entry.delete(0, tk.END)
        self.desc_text.delete(1.0, tk.END)
        self.current_expense_id = None
        
    def add_expense(self):
        """Add new expense"""
        category = self.category_entry.get().strip()
        expense_date = self.date_entry.get().strip()
        amount = self.amount_entry.get().strip()
        description = self.desc_text.get(1.0, tk.END).strip()
        
        # Validation
        if not category:
            messagebox.showerror("Error", "Category is required")
            return
        
        if not expense_date:
            messagebox.showerror("Error", "Date is required")
            return
        
        try:
            amount = float(amount)
            if amount <= 0:
                raise ValueError("Amount must be positive")
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid amount")
            return
        
        # Parse month_year from date
        try:
            date_obj = datetime.strptime(expense_date, '%Y-%m-%d')
            month_year = date_obj.strftime('%Y-%m')
        except ValueError:
            messagebox.showerror("Error", "Please enter date in YYYY-MM-DD format")
            return
        
        # Insert expense
        query = """
            INSERT INTO expenses (category, date, amount, description, month_year)
            VALUES (?, ?, ?, ?, ?)
        """
        params = (category, expense_date, amount, description, month_year)
        
        try:
            self.db.execute_query(query, params)
            messagebox.showinfo("Success", "Expense added successfully!")
            self.clear_form()
            self.load_expenses()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add expense: {str(e)}")
            
    def edit_expense_dialog(self):
        """Open dialog to edit selected expense"""
        if not self.current_expense_id:
            messagebox.showerror("Error", "Please select an expense to edit")
            return
        
        # Get expense details
        expense = self.db.fetch_one("SELECT * FROM expenses WHERE id = ?", (self.current_expense_id,))
        
        if not expense:
            messagebox.showerror("Error", "Expense not found")
            return
        
        # Create edit dialog
        edit_window = tk.Toplevel(self.window)
        edit_window.title("Edit Expense")
        edit_window.geometry("400x400")
        edit_window.configure(bg='white')
        edit_window.transient(self.window)
        edit_window.grab_set()
        
        tk.Label(edit_window, text="Edit Expense", 
                font=("Arial", 14, "bold"), bg='white').pack(pady=20)
        
        # Form frame
        form_frame = tk.Frame(edit_window, bg='white')
        form_frame.pack(padx=20, pady=10)
        
        # Category
        tk.Label(form_frame, text="Category:", bg='white', fg='#34495E').grid(row=0, column=0, sticky='w', pady=10)
        category_entry = tk.Entry(form_frame, width=30, font=("Arial", 11))
        category_entry.insert(0, expense['category'])
        category_entry.grid(row=0, column=1, pady=10, padx=(10, 0))
        
        # Date
        tk.Label(form_frame, text="Date (YYYY-MM-DD):", bg='white', fg='#34495E').grid(row=1, column=0, sticky='w', pady=10)
        date_entry = tk.Entry(form_frame, width=30, font=("Arial", 11))
        date_entry.insert(0, expense['date'])
        date_entry.grid(row=1, column=1, pady=10, padx=(10, 0))
        
        # Amount
        tk.Label(form_frame, text="Amount (PKR):", bg='white', fg='#34495E').grid(row=2, column=0, sticky='w', pady=10)
        amount_entry = tk.Entry(form_frame, width=30, font=("Arial", 11))
        amount_entry.insert(0, str(expense['amount']))
        amount_entry.grid(row=2, column=1, pady=10, padx=(10, 0))
        
        # Description
        tk.Label(form_frame, text="Description:", bg='white', fg='#34495E').grid(row=3, column=0, sticky='nw', pady=10)
        desc_text = tk.Text(form_frame, width=30, height=4, font=("Arial", 11))
        desc_text.insert(1.0, expense['description'] or '')
        desc_text.grid(row=3, column=1, pady=10, padx=(10, 0))
        
        def save_changes():
            """Save edited expense"""
            category = category_entry.get().strip()
            expense_date = date_entry.get().strip()
            amount_str = amount_entry.get().strip()
            description = desc_text.get(1.0, tk.END).strip()
            
            # Validation
            if not category:
                messagebox.showerror("Error", "Category is required")
                return
            
            if not expense_date:
                messagebox.showerror("Error", "Date is required")
                return
            
            try:
                amount = float(amount_str)
                if amount <= 0:
                    raise ValueError("Amount must be positive")
            except ValueError:
                messagebox.showerror("Error", "Please enter a valid amount")
                return
            
            # Parse month_year from date
            try:
                date_obj = datetime.strptime(expense_date, '%Y-%m-%d')
                month_year = date_obj.strftime('%Y-%m')
            except ValueError:
                messagebox.showerror("Error", "Please enter date in YYYY-MM-DD format")
                return
            
            # Update expense
            query = """
                UPDATE expenses 
                SET category = ?, date = ?, amount = ?, description = ?, month_year = ?
                WHERE id = ?
            """
            params = (category, expense_date, amount, description, month_year, self.current_expense_id)
            
            try:
                self.db.execute_query(query, params)
                messagebox.showinfo("Success", "Expense updated successfully!")
                edit_window.destroy()
                self.load_expenses()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to update expense: {str(e)}")
        
        # Buttons
        button_frame = tk.Frame(edit_window, bg='white')
        button_frame.pack(pady=20)
        
        tk.Button(button_frame, text="Save Changes", command=save_changes,
                 bg='#27AE60', fg='white', font=("Arial", 11), width=15).pack(side=tk.LEFT, padx=10)
        
        tk.Button(button_frame, text="Cancel", command=edit_window.destroy,
                 bg='#95A5A6', fg='white', font=("Arial", 11), width=15).pack(side=tk.LEFT, padx=10)
            
    def delete_expense(self):
        """Delete selected expense"""
        selection = self.expense_tree.selection()
        if not selection:
            messagebox.showerror("Error", "Please select an expense to delete")
            return
        
        item = self.expense_tree.item(selection[0])
        expense_id = item['values'][0]
        category = item['values'][2]
        amount = item['values'][4]
        
        if not messagebox.askyesno("Confirm Delete", 
                                  f"Are you sure you want to delete expense?\nCategory: {category}\nAmount: {amount}"):
            return
        
        # Delete expense
        query = "DELETE FROM expenses WHERE id = ?"
        
        try:
            self.db.execute_query(query, (expense_id,))
            messagebox.showinfo("Success", "Expense deleted successfully!")
            self.clear_form()
            self.load_expenses()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete expense: {str(e)}")
    
    def generate_date_range_report(self):
        """Generate expense report for date range"""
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
        
        # Generate PDF
        from pdf.generator import PDFGenerator
        pdf_gen = PDFGenerator()
        
        try:
            filename = pdf_gen.generate_expense_report(
                expenses,
                f"{start_date} to {end_date}",
                total_amount
            )
            
            messagebox.showinfo("Success", f"Report generated successfully!\n\nFile: {os.path.basename(filename)}")
            
            # Ask to open file
            if messagebox.askyesno("Open File", "Do you want to open the PDF file?"):
                os.startfile(filename)
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate report: {str(e)}")