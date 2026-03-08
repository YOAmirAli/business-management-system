import tkinter as tk
from pdf.generator import PDFGenerator
from tkinter import ttk, messagebox
import os

class InventoryManager:
    def __init__(self, parent, db):
        self.parent = parent
        self.db = db
        self.setup_ui()
        self.load_products()
    
    def setup_ui(self):
        """Setup inventory management UI"""
        self.window = tk.Toplevel(self.parent)
        self.window.title("Inventory Management")
        self.window.geometry("1000x600")
        self.window.configure(bg='white')
        
        # Title
        title_label = tk.Label(self.window, text="📦 Product Inventory", 
                              font=("Arial", 18, "bold"), bg='white', fg='#2C3E50')
        title_label.pack(pady=(20, 10))
        
        # Main content frame
        main_frame = tk.Frame(self.window, bg='white')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Left panel - Form
        form_frame = tk.Frame(main_frame, bg='white', relief=tk.RAISED, bd=2)
        form_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        
        tk.Label(form_frame, text="Add/Edit Product", font=("Arial", 14, "bold"), 
                bg='white', fg='#34495E').pack(pady=20)
        
        # Form fields
        fields_frame = tk.Frame(form_frame, bg='white')
        fields_frame.pack(padx=20, pady=10)
        
        # Product Name
        tk.Label(fields_frame, text="Product Name:", bg='white', fg='#34495E', 
                anchor='w').grid(row=0, column=0, pady=10, sticky='w')
        self.name_entry = tk.Entry(fields_frame, width=30, font=("Arial", 11))
        self.name_entry.grid(row=0, column=1, pady=10, padx=(10, 0))
        
        # Description
        tk.Label(fields_frame, text="Description:", bg='white', fg='#34495E', 
                anchor='w').grid(row=1, column=0, pady=10, sticky='w')
        self.desc_entry = tk.Entry(fields_frame, width=30, font=("Arial", 11))
        self.desc_entry.grid(row=1, column=1, pady=10, padx=(10, 0))
        
        # Quantity
        tk.Label(fields_frame, text="Quantity:", bg='white', fg='#34495E', 
                anchor='w').grid(row=2, column=0, pady=10, sticky='w')
        self.qty_entry = tk.Entry(fields_frame, width=30, font=("Arial", 11))
        self.qty_entry.grid(row=2, column=1, pady=10, padx=(10, 0))
        
        # Price
        tk.Label(fields_frame, text="Price (PKR):", bg='white', fg='#34495E', 
                anchor='w').grid(row=3, column=0, pady=10, sticky='w')
        self.price_entry = tk.Entry(fields_frame, width=30, font=("Arial", 11))
        self.price_entry.grid(row=3, column=1, pady=10, padx=(10, 0))
        
        # Low Stock Threshold
        tk.Label(fields_frame, text="Low Stock Alert:", bg='white', fg='#34495E', 
                anchor='w').grid(row=4, column=0, pady=10, sticky='w')
        self.threshold_entry = tk.Entry(fields_frame, width=30, font=("Arial", 11))
        self.threshold_entry.insert(0, "10")
        self.threshold_entry.grid(row=4, column=1, pady=10, padx=(10, 0))
        
        # Button Frame
        button_frame = tk.Frame(fields_frame, bg='white')
        button_frame.grid(row=5, column=0, columnspan=2, pady=20)
        
        # Buttons
        tk.Button(button_frame, text="Add Product", command=self.add_product,
                 bg='#27AE60', fg='white', font=("Arial", 11), width=15).pack(side=tk.LEFT, padx=5)
        
        tk.Button(button_frame, text="Update Product", command=self.update_product,
                 bg='#3498DB', fg='white', font=("Arial", 11), width=15).pack(side=tk.LEFT, padx=5)
        
        tk.Button(button_frame, text="Clear Form", command=self.clear_form,
                 bg='#95A5A6', fg='white', font=("Arial", 11), width=15).pack(side=tk.LEFT, padx=5)
        
        # Right panel - Product List
        list_frame = tk.Frame(main_frame, bg='white')
        list_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Search frame
        search_frame = tk.Frame(list_frame, bg='white')
        search_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(search_frame, text="Search:", bg='white', fg='#34495E').pack(side=tk.LEFT)
        self.search_entry = tk.Entry(search_frame, width=25, font=("Arial", 11))
        self.search_entry.pack(side=tk.LEFT, padx=10)
        
        # Search button
        tk.Button(search_frame, text="🔍 Search", command=self.search_products,
                 bg='#3498DB', fg='white', font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        
        tk.Button(search_frame, text="Show All", command=self.load_products,
                 bg='#95A5A6', fg='white', font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        
        # Search by options
        self.search_by = tk.StringVar(value="name")
        search_options = tk.Frame(search_frame, bg='white')
        search_options.pack(side=tk.LEFT, padx=20)
        
        tk.Radiobutton(search_options, text="Name", variable=self.search_by, value="name",
                      bg='white', fg='#34495E', font=("Arial", 9)).pack(side=tk.LEFT)
        tk.Radiobutton(search_options, text="ID", variable=self.search_by, value="id",
                      bg='white', fg='#34495E', font=("Arial", 9)).pack(side=tk.LEFT, padx=5)
        
        # Product Treeview
        tree_frame = tk.Frame(list_frame, bg='white')
        tree_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create Treeview
        columns = ('ID', 'Name', 'Description', 'Quantity', 'Price', 'Low Stock')
        self.tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=20)
        
        # Define headings
        for col in columns:
            self.tree.heading(col, text=col)
            if col == 'ID':
                self.tree.column(col, width=50)
            elif col in ['Quantity', 'Low Stock']:
                self.tree.column(col, width=80)
            elif col == 'Price':
                self.tree.column(col, width=100)
            else:
                self.tree.column(col, width=150)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Bind selection
        self.tree.bind('<<TreeviewSelect>>', self.on_product_select)
        
        # Action buttons for selected product
        action_frame = tk.Frame(list_frame, bg='white')
        action_frame.pack(fill=tk.X, pady=10)
        
        tk.Button(action_frame, text="Delete Selected", command=self.delete_product,
                 bg='#E74C3C', fg='white', font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        
        tk.Button(action_frame, text="Update Stock", command=self.update_stock_dialog,
                 bg='#F39C12', fg='white', font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        
        tk.Button(action_frame, text="Generate Report", command=self.generate_report,
                 bg='#9B59B6', fg='white', font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        
        # Status label
        self.status_label = tk.Label(list_frame, text=f"Total Products: 0", 
                                    bg='white', fg='#7F8C8D', font=("Arial", 9))
        self.status_label.pack(pady=5)
    
    def load_products(self, search_term=None, search_by="name"):
        """Load products into treeview"""
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Build query
        if search_term:
            if search_by == "id":
                # Search by ID (exact match)
                query = """
                    SELECT id, name, description, quantity, price, low_stock_threshold 
                    FROM products 
                    WHERE id = ?
                    ORDER BY name
                """
                try:
                    search_id = int(search_term)
                    params = (search_id,)
                    self.status_label.config(text=f"Searching by ID: {search_id}")
                except ValueError:
                    self.status_label.config(text="Invalid ID. Please enter a number.")
                    return
            else:  # search by name
                query = """
                    SELECT id, name, description, quantity, price, low_stock_threshold 
                    FROM products 
                    WHERE name LIKE ? OR description LIKE ?
                    ORDER BY name
                """
                params = (f'%{search_term}%', f'%{search_term}%')
                self.status_label.config(text=f"Searching for: {search_term}")
        else:
            query = """
                SELECT id, name, description, quantity, price, low_stock_threshold 
                FROM products 
                ORDER BY name
            """
            params = ()
            self.status_label.config(text="Showing all products")
        
        products = self.db.fetch_all(query, params)
        
        # Add products to treeview
        low_stock_count = 0
        for product in products:
            # Highlight low stock items
            tags = ()
            if product['quantity'] <= product['low_stock_threshold']:
                tags = ('low_stock',)
                low_stock_count += 1
            
            self.tree.insert('', tk.END, values=(
                product['id'],
                product['name'],
                product['description'] or '',
                product['quantity'],
                f"PKR {product['price']:,.2f}",
                product['low_stock_threshold']
            ), tags=tags)
        
        # Update status
        total_products = len(products)
        status_text = f"Found {total_products} product(s)"
        if low_stock_count > 0:
            status_text += f" | ⚠️ {low_stock_count} low stock item(s)"
        self.status_label.config(text=status_text)
        
        # Configure tag for low stock
        self.tree.tag_configure('low_stock', background='#FFE5E5')
    
    def search_products(self):
        """Search products by name, description, or ID"""
        search_term = self.search_entry.get().strip()
        
        if search_term:
            search_by = self.search_by.get()
            self.load_products(search_term, search_by)
        else:
            self.load_products()
    
    def on_product_select(self, event):
        """Load selected product into form"""
        selection = self.tree.selection()
        if selection:
            item = self.tree.item(selection[0])
            values = item['values']
            
            # Clear form
            self.clear_form()
            
            # Load values
            self.current_id = values[0]
            self.name_entry.insert(0, values[1])
            self.desc_entry.insert(0, values[2])
            self.qty_entry.insert(0, values[3])
            
            # Remove 'PKR ' prefix and commas from price
            price_str = str(values[4]).replace('PKR ', '').replace(',', '')
            self.price_entry.insert(0, price_str)
            
            self.threshold_entry.delete(0, tk.END)
            self.threshold_entry.insert(0, values[5])
    
    def add_product(self):
        """Add new product"""
        name = self.name_entry.get().strip()
        description = self.desc_entry.get().strip()
        quantity = self.qty_entry.get().strip()
        price = self.price_entry.get().strip()
        threshold = self.threshold_entry.get().strip()
        
        # Validation
        if not name:
            messagebox.showerror("Error", "Product name is required")
            return
        
        try:
            quantity = int(quantity) if quantity else 0
            price = float(price) if price else 0.0
            threshold = int(threshold) if threshold else 10
        except ValueError:
            messagebox.showerror("Error", "Please enter valid numbers for quantity, price, and threshold")
            return
        
        # Insert into database
        query = """
            INSERT INTO products (name, description, quantity, price, low_stock_threshold)
            VALUES (?, ?, ?, ?, ?)
        """
        params = (name, description, quantity, price, threshold)
        
        try:
            self.db.execute_query(query, params)
            messagebox.showinfo("Success", "Product added successfully!")
            self.clear_form()
            self.load_products()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add product: {str(e)}")
    
    def update_product(self):
        """Update selected product"""
        if not hasattr(self, 'current_id'):
            messagebox.showerror("Error", "Please select a product to update")
            return
        
        name = self.name_entry.get().strip()
        description = self.desc_entry.get().strip()
        quantity = self.qty_entry.get().strip()
        price = self.price_entry.get().strip()
        threshold = self.threshold_entry.get().strip()
        
        # Validation
        if not name:
            messagebox.showerror("Error", "Product name is required")
            return
        
        try:
            quantity = int(quantity) if quantity else 0
            price = float(price) if price else 0.0
            threshold = int(threshold) if threshold else 10
        except ValueError:
            messagebox.showerror("Error", "Please enter valid numbers for quantity, price, and threshold")
            return
        
        # Update database
        query = """
            UPDATE products 
            SET name = ?, description = ?, quantity = ?, price = ?, low_stock_threshold = ?
            WHERE id = ?
        """
        params = (name, description, quantity, price, threshold, self.current_id)
        
        try:
            self.db.execute_query(query, params)
            messagebox.showinfo("Success", "Product updated successfully!")
            self.clear_form()
            self.load_products()
            delattr(self, 'current_id')
        except Exception as e:
            messagebox.showerror("Error", f"Failed to update product: {str(e)}")
    
    def delete_product(self):
        """Delete selected product"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showerror("Error", "Please select a product to delete")
            return
        
        item = self.tree.item(selection[0])
        product_id = item['values'][0]
        product_name = item['values'][1]
        
        # Confirm deletion
        if not messagebox.askyesno("Confirm Delete", 
                                  f"Are you sure you want to delete '{product_name}'?"):
            return
        
        # Delete from database
        query = "DELETE FROM products WHERE id = ?"
        
        try:
            self.db.execute_query(query, (product_id,))
            messagebox.showinfo("Success", "Product deleted successfully!")
            self.clear_form()
            self.load_products()
            if hasattr(self, 'current_id'):
                delattr(self, 'current_id')
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete product: {str(e)}")
    
    def update_stock_dialog(self):
        """Open dialog to update stock quantity"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showerror("Error", "Please select a product")
            return
        
        item = self.tree.item(selection[0])
        product_id = item['values'][0]
        product_name = item['values'][1]
        current_qty = item['values'][3]
        
        # Create dialog
        dialog = tk.Toplevel(self.window)
        dialog.title(f"Update Stock - {product_name}")
        dialog.geometry("300x200")
        dialog.configure(bg='white')
        
        tk.Label(dialog, text=f"Product: {product_name}", 
                font=("Arial", 11, "bold"), bg='white').pack(pady=20)
        
        tk.Label(dialog, text=f"Current Stock: {current_qty}", 
                bg='white').pack()
        
        tk.Label(dialog, text="New Quantity:", bg='white').pack(pady=10)
        
        qty_var = tk.StringVar(value=str(current_qty))
        qty_entry = tk.Entry(dialog, textvariable=qty_var, font=("Arial", 11))
        qty_entry.pack(pady=5)
        
        def update_stock():
            try:
                new_qty = int(qty_var.get())
                query = "UPDATE products SET quantity = ? WHERE id = ?"
                self.db.execute_query(query, (new_qty, product_id))
                messagebox.showinfo("Success", "Stock updated successfully!")
                dialog.destroy()
                self.load_products()
            except ValueError:
                messagebox.showerror("Error", "Please enter a valid number")
        
        tk.Button(dialog, text="Update Stock", command=update_stock,
                 bg='#3498DB', fg='white').pack(pady=20)
    
    def generate_report(self):
        """Generate inventory report PDF"""
        try:
            from pdf.generator import PDFGenerator
            
            # Get all products
            products = self.db.fetch_all("""
                SELECT name, description, quantity, price, low_stock_threshold 
                FROM products 
                ORDER BY name
            """)
            
            if not products:
                messagebox.showinfo("No Data", "No products found to generate report")
                return
            
            # Generate PDF
            pdf_gen = PDFGenerator()
            filename = pdf_gen.generate_inventory_report(products)
            
            messagebox.showinfo("Success", f"Inventory report generated!\n\nFile: {os.path.basename(filename)}")
            
            # Ask to open file
            if messagebox.askyesno("Open File", "Do you want to open the PDF file?"):
                os.startfile(filename)
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate report: {str(e)}")
    
    def clear_form(self):
        """Clear all form fields"""
        self.name_entry.delete(0, tk.END)
        self.desc_entry.delete(0, tk.END)
        self.qty_entry.delete(0, tk.END)
        self.price_entry.delete(0, tk.END)
        self.threshold_entry.delete(0, tk.END)
        self.threshold_entry.insert(0, "10")