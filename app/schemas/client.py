"""Client schemas"""

from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime


class ClientCreate(BaseModel):
    lead_id: Optional[int] = None
    company_id: Optional[int] = None
    client_name: str
    contact_name: Optional[str] = None
    contact_email: Optional[EmailStr] = None
    contact_phone: Optional[str] = None
    owner_id: Optional[int] = None
    contract_start: Optional[datetime] = None
    contract_end: Optional[datetime] = None
    contract_value: Optional[float] = None
    notes: Optional[str] = None
    enable_portal: bool = True
    portal_password: Optional[str] = None


class ClientUpdate(BaseModel):
    client_name: Optional[str] = None
    contact_name: Optional[str] = None
    contact_email: Optional[EmailStr] = None
    status: Optional[str] = None
    notes: Optional[str] = None
    portal_enabled: Optional[bool] = None


class ClientResponse(BaseModel):
    id: int
    client_token: str
    client_number: str
    lead_id: Optional[int] = None
    company_id: Optional[int] = None
    client_name: str
    contact_name: Optional[str] = None
    contact_email: Optional[str] = None
    portal_enabled: bool
    status: str
    contract_start: Optional[datetime] = None
    contract_end: Optional[datetime] = None
    contract_value: Optional[float] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class ClientListResponse(BaseModel):
    id: int
    client_number: str
    client_name: str
    contact_name: Optional[str] = None
    status: str
    contract_value: Optional[float] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class ClientPortalLogin(BaseModel):
    client_token: str
    password: str


class ClientPortalToken(BaseModel):
    portal_token: str
    expires_in: int


class ClientPortalInfo(BaseModel):
    client_number: str
    client_name: str
    contact_name: Optional[str] = None
    status: str
    active_subscriptions: List[Dict[str, Any]] = []
    recent_invoices: List[Dict[str, Any]] = []
    pending_deliverables: List[Dict[str, Any]] = []
    unread_messages: int
