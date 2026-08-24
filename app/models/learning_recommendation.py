"""Learning Recommendation model"""

from sqlalchemy import Column, Integer, String, Float, Text, ForeignKey, Index, DateTime, JSON
from sqlalchemy.orm import relationship
from app.database.base import Base, TimestampMixin


class LearningRecommendation(Base, TimestampMixin):
    __tablename__ = "learning_recommendations"
    
    __table_args__ = (Index('idx_lrec_category', 'category'),)
    
    id = Column(Integer, primary_key=True, index=True)
    category = Column(String(50), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text)
    
    current_value = Column(String(255))
    recommended_value = Column(String(255))
    
    estimated_impact = Column(Float)
    confidence_score = Column(Float)
    priority = Column(Integer, default=5)
    
    supporting_data = Column(JSON)
    insights_used = Column(JSON)
    
    status = Column(String(20), default="pending", index=True)
    approved_by_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    approved_at = Column(DateTime(timezone=True))
    rejection_reason = Column(Text)
    implementation_notes = Column(Text)
    
    expires_at = Column(DateTime(timezone=True))
    recommendation_metadata = Column(JSON)
    
    approved_by = relationship("User", backref="approved_recommendations")
