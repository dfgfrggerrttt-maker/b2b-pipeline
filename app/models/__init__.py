"""Database models"""

from app.models.user import User, Role, user_roles
from app.models.audit_log import AuditLog
from app.models.token_blacklist import TokenBlacklist
from app.models.setting import Setting
from app.models.country import Country
from app.models.industry import Industry
from app.models.company import Company, CompanyContact, CompanySource
from app.models.company_intelligence import CompanyIntelligence
from app.models.digital_audit import DigitalAudit, AuditFinding
from app.models.opportunity import Opportunity
from app.models.service import Service
from app.models.lead import Lead
from app.models.lead_score import LeadScore
from app.models.service_match import ServiceMatch
from app.models.scoring_rule import ScoringRule
from app.models.demo import Demo
from app.models.demo_event import DemoEvent
from app.models.pricing_rule import PricingRule
from app.models.roi_calculation import ROICalculation
from app.models.message_template import MessageTemplate
from app.models.message import Message
from app.models.campaign import Campaign
from app.models.outreach_sequence import OutreachSequence
from app.models.followup import Followup
from app.models.suppression import SuppressionEntry
from app.models.consent import ConsentRecord
from app.models.proposal import Proposal
from app.models.client import Client
from app.models.deliverable import Deliverable
from app.models.invoice import Invoice
from app.models.subscription import Subscription
from app.models.client_message import ClientMessage
from app.models.analytics_event import AnalyticsEvent
from app.models.market_insight import MarketInsight
from app.models.learning_recommendation import LearningRecommendation

__all__ = [
    "User", "Role", "user_roles", "AuditLog", "TokenBlacklist", "Setting",
    "Country", "Industry", "Company", "CompanyContact", "CompanySource",
    "CompanyIntelligence", "DigitalAudit", "AuditFinding", "Opportunity",
    "Service", "Lead", "LeadScore", "ServiceMatch", "ScoringRule",
    "Demo", "DemoEvent", "PricingRule", "ROICalculation",
    "MessageTemplate", "Message", "Campaign", "OutreachSequence",
    "Followup", "SuppressionEntry", "ConsentRecord",
    "Proposal", "Client", "Deliverable", "Invoice", "Subscription", "ClientMessage",
    "AnalyticsEvent", "MarketInsight", "LearningRecommendation"
]
