from sqlalchemy import Column, Integer, String, Float, DateTime, JSON, Index
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class Workflow(Base):
    __tablename__ = "workflows"
    
    id = Column(Integer, primary_key=True, index=True)
    workflow_name = Column(String, index=True)
    platform = Column(String, index=True)  # youtube, forum, google
    country = Column(String, index=True)   # US, IN, Global
    
    # Metrics (stored as JSON for flexibility)
    popularity_metrics = Column(JSON)
    
    # Metadata
    source_url = Column(String, nullable=True)
    collected_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Additional fields
    category = Column(String, nullable=True, index=True)
    composite_score = Column(Float, nullable=True)
    
    # Create composite indexes for common queries
    __table_args__ = (
        Index('idx_platform_country', 'platform', 'country'),
        Index('idx_category_platform', 'category', 'platform'),
    )