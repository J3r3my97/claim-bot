from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Dict, Any
from datetime import datetime, date
from uuid import UUID


class UserBase(BaseModel):
    email: EmailStr


class UserCreate(UserBase):
    pass


class User(UserBase):
    id: UUID
    forward_email: str
    created_at: datetime

    class Config:
        from_attributes = True


class WarrantyBase(BaseModel):
    product_name: str
    brand: Optional[str] = None
    model_number: Optional[str] = None
    serial_number: Optional[str] = None
    purchase_date: Optional[date] = None
    purchase_price: Optional[float] = None
    store_name: Optional[str] = None
    warranty_end_date: Optional[date] = None
    warranty_months: Optional[int] = None
    extended_warranty: bool = False


class WarrantyCreate(WarrantyBase):
    user_id: UUID
    receipt_url: Optional[str] = None
    original_email: Optional[str] = None
    extracted_data: Optional[Dict[str, Any]] = None


class Warranty(WarrantyBase):
    id: UUID
    user_id: UUID
    receipt_url: Optional[str] = None
    extracted_data: Optional[Dict[str, Any]] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ReminderBase(BaseModel):
    warranty_id: UUID
    reminder_date: date
    reminder_type: str


class ReminderCreate(ReminderBase):
    pass


class Reminder(ReminderBase):
    id: UUID
    sent: bool = False
    sent_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class EmailWebhookData(BaseModel):
    """Model for SendGrid Inbound Parse webhook data"""
    from_email: str = Field(..., alias="from")
    to: str
    subject: str
    text: Optional[str] = None
    html: Optional[str] = None
    attachments: Optional[List[Dict[str, Any]]] = None

    class Config:
        populate_by_name = True


class WarrantyExtractionResult(BaseModel):
    """Result from AI extraction"""
    product_name: Optional[str] = None
    brand: Optional[str] = None
    model_number: Optional[str] = None
    serial_number: Optional[str] = None
    purchase_date: Optional[str] = None  # Will be parsed to date
    purchase_price: Optional[float] = None
    store_name: Optional[str] = None
    warranty_months: Optional[int] = None
    extended_warranty_purchased: bool = False
    product_category: Optional[str] = None
    payment_method: Optional[str] = None
    confidence_score: Optional[float] = None


class WarrantyEnrichedData(BaseModel):
    """Enriched warranty data after processing"""
    product_name: str
    brand: Optional[str] = None
    model_number: Optional[str] = None
    serial_number: Optional[str] = None
    purchase_date: Optional[date] = None
    purchase_price: Optional[float] = None
    store_name: Optional[str] = None
    warranty_months: int
    warranty_source: str  # 'standard', 'explicit', 'extended'
    warranty_end_date: Optional[date] = None
    extended_warranty_end: Optional[date] = None
    product_category: Optional[str] = None
    payment_method: Optional[str] = None
    reminders: List[Dict[str, str]] = []
