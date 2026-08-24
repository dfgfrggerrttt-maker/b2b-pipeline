"""Pricing schemas"""

from pydantic import BaseModel, field_validator, model_validator
from typing import Optional
from datetime import datetime


class PricingRuleCreate(BaseModel):
    name: str
    description: Optional[str] = None
    service_code: Optional[str] = None
    country_code: Optional[str] = None
    industry_code: Optional[str] = None
    hot_lead_multiplier: float = 1.15
    warm_lead_multiplier: float = 1.0
    medium_lead_multiplier: float = 0.9
    low_lead_multiplier: float = 0.8
    max_discount_percentage: float = 30.0
    min_price_percentage: float = 50.0
    priority: int = 0
    
    @model_validator(mode='after')
    def validate_multipliers(self):
        if self.hot_lead_multiplier < 1.0:
            raise ValueError('Hot lead multiplier must be >= 1.0')
        if self.low_lead_multiplier > 1.0:
            raise ValueError('Low lead multiplier must be <= 1.0')
        return self


class PricingRuleUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    hot_lead_multiplier: Optional[float] = None
    warm_lead_multiplier: Optional[float] = None
    medium_lead_multiplier: Optional[float] = None
    low_lead_multiplier: Optional[float] = None
    max_discount_percentage: Optional[float] = None
    min_price_percentage: Optional[float] = None
    priority: Optional[int] = None
    is_active: Optional[bool] = None


class PricingRuleResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    service_code: Optional[str] = None
    country_code: Optional[str] = None
    industry_code: Optional[str] = None
    hot_lead_multiplier: float
    warm_lead_multiplier: float
    medium_lead_multiplier: float
    low_lead_multiplier: float
    max_discount_percentage: float
    min_price_percentage: float
    priority: int
    is_active: bool
    is_default: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class PriceCalculationRequest(BaseModel):
    lead_id: int
    service_id: Optional[int] = None
    service_code: Optional[str] = None
    custom_discount: Optional[float] = None
    
    @field_validator('custom_discount')
    @classmethod
    def validate_custom_discount(cls, v):
        if v is not None and (v < 0 or v > 100):
            raise ValueError('Custom discount must be between 0 and 100')
        return v


class PriceCalculationResponse(BaseModel):
    lead_id: int
    service_code: str
    service_name: str
    base_price: float
    recommended_price: float
    minimum_allowed_price: float
    maximum_price: float
    monthly_price: Optional[float] = None
    discount_applied: float
    currency: str
    pricing_rule_used: Optional[str] = None
    calculation_notes: Optional[str] = None
