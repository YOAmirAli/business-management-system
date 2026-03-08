import sqlite3
import os
from datetime import datetime

class Database:
    def __init__(self):
        # Ensure data directory exists
        os.makedirs('data', exist_ok=True)
        self.db_path = 'data/business.db'
        self.init_database()
    
    def get_connection(self):
        """Get database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_database(self):
        """Initialize database tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Products/Inventory table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                quantity INTEGER DEFAULT 0,
                price REAL DEFAULT 0,
                low_stock_threshold INTEGER DEFAULT 10,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Customers table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS customers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT,
                email TEXT,
                address TEXT,
                balance REAL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Vendors table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS vendors (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT,
                email TEXT,
                address TEXT,
                balance REAL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Customer Transactions
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS customer_transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id INTEGER,
                type TEXT CHECK(type IN ('sale', 'payment')),
                amount REAL,
                description TEXT,
                invoice_no TEXT,
                date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (customer_id) REFERENCES customers (id)
            )
        ''')
        
        # Vendor Transactions
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS vendor_transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                vendor_id INTEGER,
                type TEXT CHECK(type IN ('purchase', 'payment')),
                amount REAL,
                description TEXT,
                date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (vendor_id) REFERENCES vendors (id)
            )
        ''')
        
        # Expenses table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT,
                description TEXT,
                amount REAL,
                date DATE,
                month_year TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # WhatsApp Messages log
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS whatsapp_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                recipient TEXT,
                message TEXT,
                pdf_path TEXT,
                sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'sent'
            )
        ''')
        
        # Create indexes
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_customer_transactions ON customer_transactions(customer_id, date)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_vendor_transactions ON vendor_transactions(vendor_id, date)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_expenses_month ON expenses(month_year)')
        
        conn.commit()
        conn.close()
    
    def execute_query(self, query, params=()):
        """Execute a query with parameters"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(query, params)
        conn.commit()
        conn.close()
        return cursor
    
    def fetch_all(self, query, params=()):
        """Fetch all rows from query"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        return rows
    
    def fetch_one(self, query, params=()):
        """Fetch single row from query"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(query, params)
        row = cursor.fetchone()
        conn.close()
        return row
    
    def backup_database(self, backup_path):
        """Create a backup of the database"""
        import shutil
        shutil.copy2(self.db_path, backup_path)
        return True
    
    # NEW METHODS FOR BALANCE CALCULATION
    def get_customer_transactions_with_balance(self, customer_id, start_date=None, end_date=None):
        """Get customer transactions with running balance"""
        query = """
            SELECT id, customer_id, type, amount, description, invoice_no, date,
                   (SELECT COALESCE(SUM(
                       CASE 
                           WHEN type = 'sale' THEN amount 
                           WHEN type = 'payment' THEN -amount 
                           ELSE 0 
                       END
                   ), 0) 
                   FROM customer_transactions ct2 
                   WHERE ct2.customer_id = ? 
                   AND ct2.date <= ct1.date 
                   AND ct2.id <= ct1.id) as balance
            FROM customer_transactions ct1
            WHERE customer_id = ?
        """
        
        params = [customer_id, customer_id]
        
        if start_date and end_date:
            query += " AND date BETWEEN ? AND ?"
            params.extend([start_date, end_date])
        
        query += " ORDER BY date, id"
        
        return self.fetch_all(query, params)
    
    def get_customer_opening_balance(self, customer_id, start_date):
        """Get opening balance before start date"""
        if not start_date:
            return 0
        
        query = """
            SELECT COALESCE(SUM(
                CASE 
                    WHEN type = 'sale' THEN amount 
                    WHEN type = 'payment' THEN -amount 
                    ELSE 0 
                END
            ), 0) as opening_balance
            FROM customer_transactions 
            WHERE customer_id = ? AND date < ?
        """
        
        result = self.fetch_one(query, (customer_id, start_date))
        return result['opening_balance'] if result else 0