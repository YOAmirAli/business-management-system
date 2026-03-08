import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import os

class Dashboard:
    def __init__(self, parent, db):
        self.parent = parent
        self.db = db
        self.setup_ui()
        self.load_dashboard_data()
    
    def setup_ui(self):
        """Setup dashboard UI"""
        # Main frame
        self.main_frame = tk.Frame(self.parent, bg='white')
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Title
        title_label = tk.Label(self.main_frame, text="Business Dashboard", 
                              font=("Arial", 24, "bold"), bg='white', fg='#2C3E50')
        title_label.pack(pady=(0, 20), anchor='w')
        
        # Date
        date_label = tk.Label(self.main_frame, text=datetime.now().strftime("%B %d, %Y"), 
                             font=("Arial", 12), bg='white', fg='#7F8C8D')
        date_label.pack(pady=(0, 30), anchor='w')
        
        # Stats Frame
        stats_frame = tk.Frame(self.main_frame, bg='white')
        stats_frame.pack(fill=tk.X, pady=(0, 30))
        
        # Stats cards
        self.total_customers_card = self.create_stat_card(stats_frame, "Total Customers", "0", "#3498DB", 0)
        self.total_products_card = self.create_stat_card(stats_frame, "Total Products", "0", "#2ECC71", 1)
        self.low_stock_card = self.create_stat_card(stats_frame, "Low Stock Items", "0", "#E74C3C", 2)
        self.total_sales_card = self.create_stat_card(stats_frame, "Monthly Sales", "PKR 0", "#9B59B6", 3)
        
        # Quick Actions Frame
        quick_frame = tk.Frame(self.main_frame, bg='white')
        quick_frame.pack(fill=tk.X, pady=(0, 20))
        
        tk.Label(quick_frame, text="Quick Actions", font=("Arial", 16, "bold"), 
                bg='white', fg='#2C3E50').pack(anchor='w', pady=(0, 10))
        
        # Quick action buttons
        action_frame = tk.Frame(quick_frame, bg='white')
        action_frame.pack(fill=tk.X)
        
        actions = [
            ("Add Product", "#3498DB", self.open_inventory),
            ("Add Customer", "#2ECC71", self.open_customers),
            ("Record Expense", "#E74C3C", self.open_expenses),
            ("Send WhatsApp", "#9B59B6", self.open_whatsapp)
        ]
        
        for i, (text, color, command) in enumerate(actions):
            btn = tk.Button(action_frame, text=text, command=command,
                          bg=color, fg='white', font=("Arial", 11, "bold"),
                          width=15, height=2)
            btn.grid(row=0, column=i, padx=5)
        
        # Recent Activity Frame
        activity_frame = tk.Frame(self.main_frame, bg='white')
        activity_frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(activity_frame, text="Recent Activity", font=("Arial", 16, "bold"), 
                bg='white', fg='#2C3E50').pack(anchor='w', pady=(0, 10))
        
        # Activity list
        activity_container = tk.Frame(activity_frame, bg='#F8F9F9', relief=tk.RAISED, bd=1)
        activity_container.pack(fill=tk.BOTH, expand=True)
        
        self.activity_text = tk.Text(activity_container, height=10, font=("Arial", 10),
                                    bg='white', fg='#34495E', wrap=tk.WORD)
        self.activity_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.activity_text.config(state=tk.DISABLED)
        
        # Refresh button
        refresh_btn = tk.Button(self.main_frame, text="Refresh Dashboard", 
                               command=self.load_dashboard_data,
                               bg='#34495E', fg='white', font=("Arial", 10))
        refresh_btn.pack(pady=20)
    
    def create_stat_card(self, parent, title, value, color, column):
        """Create a statistic card"""
        card = tk.Frame(parent, bg=color, relief=tk.RAISED, bd=2)
        card.grid(row=0, column=column, padx=10, ipadx=20, ipady=20)
        
        # Value
        value_label = tk.Label(card, text=value, font=("Arial", 24, "bold"), 
                              bg=color, fg='white')
        value_label.pack()
        
        # Title
        title_label = tk.Label(card, text=title, font=("Arial", 12), 
                              bg=color, fg='white')
        title_label.pack()
        
        return value_label
    
    def load_dashboard_data(self):
        """Load dashboard statistics"""
        # Total customers
        customers = self.db.fetch_one("SELECT COUNT(*) as count FROM customers")
        self.total_customers_card.config(text=str(customers['count']))
        
        # Total products
        products = self.db.fetch_one("SELECT COUNT(*) as count FROM products")
        self.total_products_card.config(text=str(products['count']))
        
        # Low stock items
        low_stock = self.db.fetch_one("""
            SELECT COUNT(*) as count FROM products 
            WHERE quantity <= low_stock_threshold
        """)
        self.low_stock_card.config(text=str(low_stock['count']))
        
        # Monthly sales (current month)
        current_month = datetime.now().strftime('%Y-%m')
        sales = self.db.fetch_one("""
            SELECT SUM(amount) as total FROM customer_transactions 
            WHERE type = 'sale' AND strftime('%Y-%m', date) = ?
        """, (current_month,))
        
        total_sales = sales['total'] if sales['total'] else 0
        self.total_sales_card.config(text=f"PKR {total_sales:,.2f}")
        
        # Load recent activity
        self.load_recent_activity()
    
    def load_recent_activity(self):
        """Load recent activity from database"""
        self.activity_text.config(state=tk.NORMAL)
        self.activity_text.delete(1.0, tk.END)
        
        # Get recent sales
        recent_sales = self.db.fetch_all("""
            SELECT c.name, ct.amount, ct.date 
            FROM customer_transactions ct
            JOIN customers c ON ct.customer_id = c.id
            WHERE ct.type = 'sale'
            ORDER BY ct.date DESC
            LIMIT 5
        """)
        
        # Get recent expenses
        recent_expenses = self.db.fetch_all("""
            SELECT category, amount, date 
            FROM expenses
            ORDER BY date DESC
            LIMIT 5
        """)
        
        self.activity_text.insert(tk.END, "Recent Sales:\n")
        self.activity_text.insert(tk.END, "-" * 50 + "\n")
        
        for sale in recent_sales:
            date_str = datetime.strptime(sale['date'], '%Y-%m-%d %H:%M:%S').strftime('%b %d')
            self.activity_text.insert(tk.END, 
                f"• {sale['name']}: PKR {sale['amount']:,.2f} ({date_str})\n")
        
        self.activity_text.insert(tk.END, "\nRecent Expenses:\n")
        self.activity_text.insert(tk.END, "-" * 50 + "\n")
        
        for expense in recent_expenses:
            date_str = datetime.strptime(expense['date'], '%Y-%m-%d').strftime('%b %d')
            self.activity_text.insert(tk.END, 
                f"• {expense['category']}: PKR {expense['amount']:,.2f} ({date_str})\n")
        
        self.activity_text.config(state=tk.DISABLED)
    
    def open_inventory(self):
        """Open inventory management"""
        from ui.inventory import InventoryManager
        InventoryManager(self.parent, self.db)
    
    def open_customers(self):
        """Open customer management"""
        from ui.customer_ledger import CustomerLedger
        CustomerLedger(self.parent, self.db)
    
    def open_expenses(self):
        """Open expense management"""
        from ui.expenses import ExpenseManager
        ExpenseManager(self.parent, self.db)
    
    def open_whatsapp(self):
        """Open WhatsApp manager"""
        from ui.whatsapp import WhatsAppManager
        WhatsAppManager(self.parent, self.db)