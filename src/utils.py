import os
import json
from datetime import datetime, date
import pandas as pd

def format_currency(amount):
    """Format amount as PKR currency"""
    return f"PKR {amount:,.2f}"

def format_phone(phone):
    """Format phone number"""
    if phone:
        phone = str(phone).replace(' ', '').replace('-', '')
        if phone.startswith('0'):
            phone = '+92' + phone[1:]
        elif not phone.startswith('+'):
            phone = '+92' + phone
    return phone

def get_current_month_year():
    """Get current month and year as string"""
    now = datetime.now()
    return now.strftime("%Y-%m")

def create_backup():
    """Create database backup"""
    backup_dir = 'backups'
    os.makedirs(backup_dir, exist_ok=True)
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_path = os.path.join(backup_dir, f'backup_{timestamp}.db')
    
    from database import Database
    db = Database()
    return db.backup_database(backup_path)

def export_to_excel(data, filename, sheet_name='Sheet1'):
    """Export data to Excel file"""
    df = pd.DataFrame(data)
    filepath = os.path.join('reports', filename)
    os.makedirs('reports', exist_ok=True)
    df.to_excel(filepath, sheet_name=sheet_name, index=False)
    return filepath