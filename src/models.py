"""
Data models for the Business Management System
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional

@dataclass
class Product:
    """Product model"""
    id: Optional[int] = None
    name: str = ""
    description: str = ""
    quantity: int = 0
    price: float = 0.0
    low_stock_threshold: int = 10
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

@dataclass
class Customer:
    """Customer model"""
    id: Optional[int] = None
    name: str = ""
    phone: str = ""
    email: str = ""
    address: str = ""
    balance: float = 0.0
    created_at: Optional[datetime] = None

@dataclass
class Vendor:
    """Vendor model"""
    id: Optional[int] = None
    name: str = ""
    phone: str = ""
    email: str = ""
    address: str = ""
    balance: float = 0.0
    created_at: Optional[datetime] = None

@dataclass
class CustomerTransaction:
    """Customer transaction model"""
    id: Optional[int] = None
    customer_id: int = 0
    type: str = ""  # 'sale' or 'payment'
    amount: float = 0.0
    description: str = ""
    invoice_no: str = ""
    date: Optional[datetime] = None

@dataclass
class VendorTransaction:
    """Vendor transaction model"""
    id: Optional[int] = None
    vendor_id: int = 0
    type: str = ""  # 'purchase' or 'payment'
    amount: float = 0.0
    description: str = ""
    date: Optional[datetime] = None

@dataclass
class Expense:
    """Expense model"""
    id: Optional[int] = None
    category: str = ""
    description: str = ""
    amount: float = 0.0
    date: str = ""
    month_year: str = ""
    created_at: Optional[datetime] = None

@dataclass
class WhatsAppLog:
    """WhatsApp message log model"""
    id: Optional[int] = None
    recipient: str = ""
    message: str = ""
    pdf_path: Optional[str] = None
    sent_at: Optional[datetime] = None
    status: str = "sent"