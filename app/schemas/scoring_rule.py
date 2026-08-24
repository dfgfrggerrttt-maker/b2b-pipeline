"""Scoring Rule schemas"""

from pydantic import BaseModel, model_validator
from typing import Optional
from datetime import datetime


class ScoringRuleCreate(BaseModel):
    name: str
    description: Optional[str] = None
    problem_severity_weight: float = 20.0
    company_size_weight: float = 8.0
    industry_weight: float = 10.0
    country_weight: float = 5.0
    digital_readiness_weight: float = 15.0
    estimated_budget_weight: float = 10.0
    roi_weight: float = 12.0
    data_quality_weight: float = 5.0
    service_fit_weight: float = 8.0
    buying_signals_weight: float = 5.0
    previous_interaction_weight: float = 2.0
    hot_threshold: int = 90
    warm_threshold: int = 70
    medium_threshold: int = 40
    
    @model_validator(mode='after')
    def validate_weights_sum(self):
        total = (
            self.problem_severity_weight + self.company_size_weight +
            self.industry_weight + self.country_weight +
            self.digital_readiness_weight + self.estimated_budget_weight +
            self.roi_weight + self.data_quality_weight +
            self.service_fit_weight + self.buying_signals_weight +
            self.previous_interaction_weight
        )
        if abs(total - 100.0) > 0.01:
            raise ValueError(f'Weights must sum to 100, got {total}')
        return self


class ScoringRuleUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None


class ScoringRuleResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    problem_severity_weight: float
    company_size_weight: float
    industry_weight: float
    country_weight: float
    digital_readiness_weight: float
    estimated_budget_weight: float
    roi_weight: float
    data_quality_weight: float
    service_fit_weight: float
    buying_signals_weight: float
    previous_interaction_weight: float
    hot_threshold: int
    warm_threshold: int
    medium_threshold: int
    is_active: bool
    is_default: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True
