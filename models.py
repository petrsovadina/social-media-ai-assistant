"""
SQLAlchemy modely pro databázi
"""

from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import create_engine
from datetime import datetime
import os

Base = declarative_base()

# Databázové připojení
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./social_media_assistant.db")
engine = create_engine(DATABASE_URL, echo=True if os.getenv("DEBUG") == "True" else False)

class User(Base):
    """Model pro uživatele."""
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Uživatelské preference
    default_tone = Column(String, default="professional")
    preferred_hashtags = Column(JSON, default=list)
    target_audience = Column(Text, default="")
    default_platforms = Column(JSON, default=list)
    
    # Nastavení API klíčů (šifrované)
    social_media_tokens = Column(JSON, default=dict)

class Post(Base):
    """Model pro příspěvky."""
    __tablename__ = "posts"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(String, index=True, default="default")
    
    # Obsah příspěvku
    text = Column(Text, nullable=False)
    hashtags = Column(JSON, default=list)
    platform = Column(String, nullable=False)
    
    # Časování
    created_at = Column(DateTime, default=datetime.utcnow)
    scheduled_time = Column(DateTime, nullable=False)
    published_at = Column(DateTime, nullable=True)
    
    # Status
    status = Column(String, default="scheduled")  # scheduled, published, failed, cancelled
    
    # Metadata
    generation_params = Column(JSON, default=dict)  # Parametry použité pro generování
    engagement_data = Column(JSON, default=dict)    # Data o engagement (pro budoucí použití)

class AgentActivity(Base):
    """Model pro sledování aktivity agenta."""
    __tablename__ = "agent_activities"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    # Typ aktivity
    activity_type = Column(String, nullable=False)  # generate_post, schedule_post, etc.
    user_id = Column(String, index=True)
    
    # Detaily aktivity
    input_data = Column(JSON, default=dict)
    output_data = Column(JSON, default=dict)
    success = Column(Boolean, default=True)
    error_message = Column(Text, nullable=True)
    
    # Performance metriky
    execution_time_ms = Column(Integer, nullable=True)
    tokens_used = Column(Integer, nullable=True)

