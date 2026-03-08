import tkinter as tk
from tkinter import ttk, messagebox
import webbrowser
from datetime import datetime
import os
import urllib.parse

class WhatsAppManager:
    def __init__(self, parent, db):
        self.parent = parent
        self.db = db
        self.setup_ui()
    
    def setup_ui(self):
        """Setup WhatsApp manager UI"""
        self.window = tk.Toplevel(self.parent)
        self.window.title("WhatsApp Messaging")
        self.window.geometry("600x500")
        self.window.configure(bg='white')
        
        # Title
        title_label = tk.Label(self.window, text="📱 WhatsApp Messenger", 
                              font=("Arial", 18, "bold"), bg='white', fg='#2C3E50')
        title_label.pack(pady=(20, 10))
        
        # Main frame
        main_frame = tk.Frame(self.window, bg='white')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=10)
        
        # Phone Number
        phone_frame = tk.Frame(main_frame, bg='white')
        phone_frame.pack(fill=tk.X, pady=(0, 15))
        
        tk.Label(phone_frame, text="Phone Number:", bg='white', fg='#34495E', 
                font=("Arial", 11)).pack(anchor='w')
        
        phone_input_frame = tk.Frame(phone_frame, bg='white')
        phone_input_frame.pack(fill=tk.X, pady=5)
        
        self.phone_entry = tk.Entry(phone_input_frame, width=40, font=("Arial", 11))
        self.phone_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # Format hint
        tk.Label(phone_frame, text="Format: 03001234567 or +923001234567", 
                bg='white', fg='#7F8C8D', font=("Arial", 9)).pack(anchor='w')
        
        # Auto-fill phone if from customer/vendor
        self.load_contact_info()
        
        # Message Template
        tk.Label(main_frame, text="Message:", bg='white', fg='#34495E', 
                font=("Arial", 11)).pack(anchor='w', pady=(10, 5))
        
        # Message text area with scrollbar
        msg_frame = tk.Frame(main_frame, bg='white')
        msg_frame.pack(fill=tk.BOTH, expand=True)
        
        self.message_text = tk.Text(msg_frame, height=10, font=("Arial", 11), 
                                   wrap=tk.WORD, bg='#F8F9F9', relief=tk.SOLID, bd=1)
        
        scrollbar = tk.Scrollbar(msg_frame, command=self.message_text.yview)
        self.message_text.configure(yscrollcommand=scrollbar.set)
        
        self.message_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Template buttons frame
        template_frame = tk.Frame(main_frame, bg='white')
        template_frame.pack(fill=tk.X, pady=10)
        
        tk.Button(template_frame, text="Balance Template", command=self.insert_balance_template,
                 bg='#3498DB', fg='white', font=("Arial", 9)).pack(side=tk.LEFT, padx=2)
        
        tk.Button(template_frame, text="Invoice Template", command=self.insert_invoice_template,
                 bg='#2ECC71', fg='white', font=("Arial", 9)).pack(side=tk.LEFT, padx=2)
        
        tk.Button(template_frame, text="Custom Template", command=self.insert_custom_template,
                 bg='#9B59B6', fg='white', font=("Arial", 9)).pack(side=tk.LEFT, padx=2)
        
        # Placeholders info
        placeholders = "Placeholders: {name}, {amount}, {balance}, {invoice_no}, {date}"
        tk.Label(main_frame, text=placeholders, bg='white', fg='#7F8C8D', 
                font=("Arial", 9)).pack(anchor='w', pady=(0, 10))
        
        # Buttons Frame
        button_frame = tk.Frame(main_frame, bg='white')
        button_frame.pack(pady=20)
        
        # Send Button
        send_btn = tk.Button(button_frame, text="📱 Send via WhatsApp Web", 
                            command=self.send_whatsapp,
                            bg='#27AE60', fg='white', 
                            font=("Arial", 12, "bold"), 
                            width=25, height=2,
                            cursor='hand2')
        send_btn.pack(side=tk.LEFT, padx=10)
        
        # Clear Button
        clear_btn = tk.Button(button_frame, text="Clear", command=self.clear_fields,
                             bg='#E74C3C', fg='white', 
                             font=("Arial", 11), 
                             width=10, height=2,
                             cursor='hand2')
        clear_btn.pack(side=tk.LEFT, padx=10)
        
        # View Logs Button
        logs_btn = tk.Button(main_frame, text="📋 View Message History", 
                           command=self.view_logs,
                           bg='#9B59B6', fg='white', 
                           font=("Arial", 10),
                           cursor='hand2')
        logs_btn.pack(pady=(0, 10))
        
        # Instructions
        instructions = """
Instructions:
1. Enter phone number (with or without +92)
2. Type your message or use templates
3. Click 'Send via WhatsApp Web'
4. WhatsApp Web will open in your browser
5. Click send in WhatsApp Web
        """
        
        tk.Label(main_frame, text=instructions, bg='white', fg='#7F8C8D',
                font=("Arial", 9), justify=tk.LEFT).pack(anchor='w', pady=(10, 0))
    
    def load_contact_info(self):
        """Load contact information from parent window"""
        try:
            # Check if parent is customer ledger
            if hasattr(self.parent, 'current_customer_id') and self.parent.current_customer_id:
                customer = self.parent.db.fetch_one("SELECT name, phone, balance FROM customers WHERE id = ?", 
                                                  (self.parent.current_customer_id,))
                if customer:
                    self.phone_entry.insert(0, customer['phone'] or '')
                    # Auto insert template
                    self.insert_balance_template()
            
            # Check if parent is vendor ledger
            elif hasattr(self.parent, 'current_vendor_id') and self.parent.current_vendor_id:
                vendor = self.parent.db.fetch_one("SELECT name, phone, balance FROM vendors WHERE id = ?", 
                                                (self.parent.current_vendor_id,))
                if vendor:
                    self.phone_entry.insert(0, vendor['phone'] or '')
                    # Auto insert template
                    self.insert_balance_template()
                    
        except Exception as e:
            print(f"Error loading contact info: {e}")
    
    def insert_balance_template(self):
        """Insert balance message template"""
        template = """Hello {name},

Your current account balance is PKR {balance}.

Please make the payment at your earliest convenience.

Thank you for your business!

Best regards,
[Your Company Name]"""
        
        self.message_text.delete(1.0, tk.END)
        self.message_text.insert(1.0, template)
    
    def insert_invoice_template(self):
        """Insert invoice message template"""
        template = """Hello {name},

Please find attached invoice #{invoice_no} dated {date} for PKR {amount}.

Payment is due within 7 days.

Thank you for your business!

Best regards,
[Your Company Name]"""
        
        self.message_text.delete(1.0, tk.END)
        self.message_text.insert(1.0, template)
    
    def insert_custom_template(self):
        """Insert custom template"""
        template = """Hello {name},

This is regarding your recent transaction.

Please contact us if you have any questions.

Best regards,
[Your Company Name]"""
        
        self.message_text.delete(1.0, tk.END)
        self.message_text.insert(1.0, template)
    
    def send_whatsapp(self):
        """Send message via WhatsApp Web"""
        phone = self.phone_entry.get().strip()
        message = self.message_text.get(1.0, tk.END).strip()
        
        if not phone:
            messagebox.showerror("Error", "Please enter phone number")
            return
        
        if not message:
            messagebox.showerror("Error", "Please enter message")
            return
        
        # Format phone number
        formatted_phone = self.format_phone_number(phone)
        
        if not formatted_phone:
            messagebox.showerror("Error", "Invalid phone number format. Use: 03001234567 or +923001234567")
            return
        
        # Create WhatsApp Web URL
        encoded_message = urllib.parse.quote(message)
        url = f"https://web.whatsapp.com/send?phone={formatted_phone}&text={encoded_message}"
        
        # Open WhatsApp Web in default browser
        try:
            webbrowser.open(url)
            
            # Log the message
            self.log_message(formatted_phone, message)
            
            # Show success message
            success_msg = "✅ WhatsApp Web opened successfully!\n\n"
            success_msg += f"📱 Phone: {formatted_phone}\n"
            success_msg += "\nJust click send in WhatsApp Web."
            
            messagebox.showinfo("Success", success_msg)
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open WhatsApp Web: {str(e)}")
    
    def format_phone_number(self, phone):
        """Format phone number for WhatsApp"""
        # Remove all non-digit characters except +
        phone = ''.join(c for c in phone if c.isdigit() or c == '+')
        
        if not phone:
            return None
        
        # If starts with 0, replace with country code
        if phone.startswith('0'):
            phone = '92' + phone[1:]
        elif phone.startswith('3') and len(phone) == 10:
            phone = '92' + phone
        elif phone.startswith('+92'):
            phone = phone[1:]  # Remove +
        elif phone.startswith('92'):
            pass  # Already correct
        else:
            return None
        
        # Ensure proper format
        if not phone.startswith('92'):
            phone = '92' + phone
        
        return phone
    
    def log_message(self, recipient, message):
        """Log message in database"""
        try:
            query = """
            INSERT INTO whatsapp_logs (recipient, message, sent_at, status)
            VALUES (?, ?, ?, ?)
            """
            params = (recipient, message, datetime.now().strftime('%Y-%m-%d %H:%M:%S'), 'sent')
            self.db.execute_query(query, params)
        except Exception as e:
            print(f"Error logging message: {e}")
    
    def view_logs(self):
        """View WhatsApp message logs"""
        logs_window = tk.Toplevel(self.window)
        logs_window.title("WhatsApp Message History")
        logs_window.geometry("800x400")
        logs_window.configure(bg='white')
        
        # Title
        tk.Label(logs_window, text="📋 Message History", 
                font=("Arial", 16, "bold"), bg='white').pack(pady=15)
        
        # Create treeview frame
        tree_frame = tk.Frame(logs_window, bg='white')
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Create treeview
        columns = ('Date', 'Recipient', 'Message', 'Status')
        tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
        
        # Define headings
        for col in columns:
            tree.heading(col, text=col)
            if col == 'Date':
                tree.column(col, width=150)
            elif col == 'Recipient':
                tree.column(col, width=120)
            elif col == 'Status':
                tree.column(col, width=80)
            else:
                tree.column(col, width=350)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Load logs
        logs = self.db.fetch_all("""
            SELECT sent_at, recipient, message, status 
            FROM whatsapp_logs 
            ORDER BY sent_at DESC
            LIMIT 50
        """)
        
        for log in logs:
            # Truncate long messages
            message_preview = log['message']
            if len(message_preview) > 60:
                message_preview = message_preview[:60] + "..."
            
            tree.insert('', tk.END, values=(
                log['sent_at'],
                log['recipient'],
                message_preview,
                log['status']
            ))
        
        # Button frame
        btn_frame = tk.Frame(logs_window, bg='white')
        btn_frame.pack(pady=10)
        
        tk.Button(btn_frame, text="Close", command=logs_window.destroy,
                 bg='#95A5A6', fg='white', font=("Arial", 10)).pack(padx=5)
    
    def clear_fields(self):
        """Clear all input fields"""
        self.phone_entry.delete(0, tk.END)
        self.message_text.delete(1.0, tk.END)