"""Application constants"""


class LeadStatus:
    NEW = "new"
    AUDITED = "audited"
    QUALIFIED = "qualified"
    CONTACTED = "contacted"
    REPLIED = "replied"
    INTERESTED = "interested"
    DEMO_VIEWED = "demo_viewed"
    MEETING = "meeting"
    PROPOSAL = "proposal"
    NEGOTIATION = "negotiation"
    WON = "won"
    LOST = "lost"


class ScoreCategory:
    HOT = "HOT"
    WARM = "WARM"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class MessageChannel:
    EMAIL = "email"
    WHATSAPP = "whatsapp"
    SMS = "sms"
    MANUAL = "manual"


class MessageStatus:
    DRAFT = "draft"
    PENDING_APPROVAL = "pending_approval"
    APPROVED = "approved"
    REJECTED = "rejected"
    SENT = "sent"
    DELIVERED = "delivered"
    READ = "read"
    REPLIED = "replied"
    FAILED = "failed"


class MessageStage:
    INITIAL = "initial"
    FOLLOWUP_1 = "followup_1"
    FOLLOWUP_2 = "followup_2"
    VALUE_MESSAGE = "value_message"
    FINAL = "final"


class ProposalStatus:
    DRAFT = "draft"
    SENT = "sent"
    VIEWED = "viewed"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    EXPIRED = "expired"
    CONVERTED = "converted"


class ClientStatus:
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"
    CHURNED = "churned"


class CampaignStatus:
    DRAFT = "draft"
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"


class SubscriptionStatus:
    ACTIVE = "active"
    PAUSED = "paused"
    CANCELLED = "cancelled"
    EXPIRED = "expired"


class InvoiceStatus:
    DRAFT = "draft"
    SENT = "sent"
    PAID = "paid"
    OVERDUE = "overdue"
    CANCELLED = "cancelled"


class FollowupStatus:
    SCHEDULED = "scheduled"
    SENT = "sent"
    SKIPPED = "skipped"
    CANCELLED = "cancelled"
    COMPLETED = "completed"


class ApprovalStatus:
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class DemoTemplateType:
    GENERIC = "generic"
    BOOKING = "booking"
    WEBSITE = "website"
    WHATSAPP = "whatsapp"
    INVOICE = "invoice"
    CRM = "crm"
    DASHBOARD = "dashboard"


class AuditAction:
    USER_LOGIN = "USER_LOGIN"
    USER_LOGOUT = "USER_LOGOUT"
    USER_CREATE = "USER_CREATE"
    USER_UPDATE = "USER_UPDATE"
    USER_DELETE = "USER_DELETE"
    COMPANY_CREATE = "COMPANY_CREATE"
    COMPANY_UPDATE = "COMPANY_UPDATE"
    LEAD_CREATE = "LEAD_CREATE"
    LEAD_UPDATE = "LEAD_UPDATE"
    DEMO_CREATE = "DEMO_CREATE"
    DEMO_VIEW = "DEMO_VIEW"
    PROPOSAL_CREATE = "PROPOSAL_CREATE"
    PROPOSAL_SEND = "PROPOSAL_SEND"
    PROPOSAL_ACCEPT = "PROPOSAL_ACCEPT"
    MESSAGE_CREATE = "MESSAGE_CREATE"
    MESSAGE_SEND = "MESSAGE_SEND"
    MESSAGE_APPROVE = "MESSAGE_APPROVE"
    CAMPAIGN_CREATE = "CAMPAIGN_CREATE"
    CLIENT_CREATE = "CLIENT_CREATE"
    INSIGHT_GENERATE = "INSIGHT_GENERATE"
    RECOMMENDATION_APPROVE = "RECOMMENDATION_APPROVE"


class ResourceType:
    USER = "user"
    LEAD = "lead"
    COMPANY = "company"
    DEMO = "demo"
    PROPOSAL = "proposal"
    MESSAGE = "message"
    CAMPAIGN = "campaign"
    CLIENT = "client"
    SERVICE = "service"
    MARKET_INSIGHT = "market_insight"
    LEARNING_RECOMMENDATION = "learning_recommendation"
    ANALYTICS_EVENT = "analytics_event"


class AnalyticsEventType:
    LEAD_CREATED = "lead_created"
    LEAD_SCORED = "lead_scored"
    LEAD_WON = "lead_won"
    LEAD_LOST = "lead_lost"
    DEMO_CREATED = "demo_created"
    DEMO_VIEWED = "demo_viewed"
    DEMO_CTA_CLICKED = "demo_cta_clicked"
    MESSAGE_SENT = "message_sent"
    MESSAGE_REPLIED = "message_replied"
    PROPOSAL_CREATED = "proposal_created"
    PROPOSAL_VIEWED = "proposal_viewed"
    PROPOSAL_ACCEPTED = "proposal_accepted"
    CLIENT_CREATED = "client_created"
    INVOICE_PAID = "invoice_paid"


class InsightType:
    COUNTRY_PERFORMANCE = "country_performance"
    INDUSTRY_PERFORMANCE = "industry_performance"
    SERVICE_PERFORMANCE = "service_performance"
    CHANNEL_PERFORMANCE = "channel_performance"


class RecommendationCategory:
    PRICING = "pricing"
    MESSAGING = "messaging"
    TARGETING = "targeting"
    SERVICE_MIX = "service_mix"


class RecommendationStatus:
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    IMPLEMENTED = "implemented"
