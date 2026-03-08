"""
Custom widgets for the Business Management System
"""

import tkinter as tk
from tkinter import ttk
from datetime import datetime

class ModernButton(tk.Button):
    """Modern styled button"""
    def __init__(self, parent, **kwargs):
        # Default styling
        defaults = {
            'bg': '#3498DB',
            'fg': 'white',
            'font': ('Arial', 10, 'bold'),
            'relief': tk.FLAT,
            'cursor': 'hand2',
            'padx': 15,
            'pady': 8,
            'bd': 0
        }
        
        # Update defaults with provided kwargs
        defaults.update(kwargs)
        
        super().__init__(parent, **defaults)
        
        # Bind hover effects
        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)
    
    def on_enter(self, e):
        """Mouse enter event"""
        self.config(bg='#2980B9')
    
    def on_leave(self, e):
        """Mouse leave event"""
        self.config(bg='#3498DB')

class StatCard(tk.Frame):
    """Statistics card widget"""
    def __init__(self, parent, title, value, color='#3498DB', **kwargs):
        super().__init__(parent, bg=color, relief=tk.RAISED, bd=2, **kwargs)
        
        # Value label
        self.value_label = tk.Label(self, text=value, 
                                   font=("Arial", 24, "bold"), 
                                   bg=color, fg='white')
        self.value_label.pack(pady=(10, 5))
        
        # Title label
        self.title_label = tk.Label(self, text=title, 
                                   font=("Arial", 12), 
                                   bg=color, fg='white')
        self.title_label.pack(pady=(0, 10))
    
    def update_value(self, new_value):
        """Update the displayed value"""
        self.value_label.config(text=new_value)

class DateEntry(tk.Frame):
    """Date entry widget with calendar icon"""
    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        
        self.date_var = tk.StringVar(value=datetime.now().strftime('%Y-%m-%d'))
        
        # Entry field
        self.entry = tk.Entry(self, textvariable=self.date_var, 
                             font=("Arial", 11), width=15)
        self.entry.pack(side=tk.LEFT)
        
        # Calendar button
        self.cal_btn = tk.Button(self, text="📅", 
                                command=self.show_calendar,
                                font=("Arial", 10), width=3)
        self.cal_btn.pack(side=tk.LEFT, padx=(5, 0))
    
    def show_calendar(self):
        """Show calendar dialog"""
        # Simple calendar dialog
        from tkinter import simpledialog
        new_date = simpledialog.askstring("Select Date", 
                                         "Enter date (YYYY-MM-DD):",
                                         initialvalue=self.date_var.get())
        if new_date:
            self.date_var.set(new_date)
    
    def get(self):
        """Get the date value"""
        return self.date_var.get()
    
    def set(self, value):
        """Set the date value"""
        self.date_var.set(value)

class SearchBox(tk.Frame):
    """Search box widget"""
    def __init__(self, parent, placeholder="Search...", **kwargs):
        super().__init__(parent, **kwargs)
        
        # Entry field
        self.entry = tk.Entry(self, font=("Arial", 11), width=30)
        self.entry.insert(0, placeholder)
        self.entry.config(fg='grey')
        self.entry.pack(side=tk.LEFT)
        
        # Search button
        self.search_btn = tk.Button(self, text="🔍", 
                                   font=("Arial", 10), width=3)
        self.search_btn.pack(side=tk.LEFT, padx=(5, 0))
        
        # Bind events
        self.entry.bind('<FocusIn>', self.on_focus_in)
        self.entry.bind('<FocusOut>', self.on_focus_out)
    
    def on_focus_in(self, event):
        """Focus in event"""
        if self.entry.get() == "Search...":
            self.entry.delete(0, tk.END)
            self.entry.config(fg='black')
    
    def on_focus_out(self, event):
        """Focus out event"""
        if not self.entry.get():
            self.entry.insert(0, "Search...")
            self.entry.config(fg='grey')
    
    def get(self):
        """Get search text"""
        text = self.entry.get()
        if text == "Search...":
            return ""
        return text

class StatusBar(tk.Frame):
    """Status bar widget"""
    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg='#2C3E50', height=30, **kwargs)
        self.pack_propagate(False)
        
        # Left side - status message
        self.status_label = tk.Label(self, text="Ready", 
                                    bg='#2C3E50', fg='white', 
                                    font=("Arial", 10))
        self.status_label.pack(side=tk.LEFT, padx=10)
        
        # Right side - time and other info
        self.time_label = tk.Label(self, text="", 
                                  bg='#2C3E50', fg='#BDC3C7', 
                                  font=("Arial", 10))
        self.time_label.pack(side=tk.RIGHT, padx=10)
        
        # Update time
        self.update_time()
    
    def update_time(self):
        """Update current time"""
        current_time = datetime.now().strftime("%I:%M %p | %b %d, %Y")
        self.time_label.config(text=current_time)
        self.after(1000, self.update_time)
    
    def set_status(self, message):
        """Set status message"""
        self.status_label.config(text=message)