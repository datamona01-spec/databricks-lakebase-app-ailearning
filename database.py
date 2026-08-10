"""Database models for Research Learning Assistant using Lakebase Postgres."""
import os
import base64
from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, ForeignKey, Table
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from databricks.sdk import WorkspaceClient

Base = declarative_base()

# Association table for many-to-many relationship between papers and collections
paper_collection = Table(
    'paper_collection',
    Base.metadata,
    Column('paper_id', Integer, ForeignKey('papers.id'), primary_key=True),
    Column('collection_id', Integer, ForeignKey('collections.id'), primary_key=True)
)


class LearningObjective(Base):
    """Learning objectives created by users."""
    __tablename__ = 'learning_objectives'
    
    id = Column(Integer, primary_key=True)
    title = Column(String(500), nullable=False)
    description = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    study_plans = relationship('StudyPlan', back_populates='objective')


class Paper(Base):
    """Research papers discovered from OpenAlex."""
    __tablename__ = 'papers'
    
    id = Column(Integer, primary_key=True)
    openalex_id = Column(String(200), unique=True, nullable=False)  # OpenAlex work ID
    title = Column(String(1000), nullable=False)
    authors = Column(Text)  # JSON string of author names
    abstract = Column(Text)
    publication_year = Column(Integer)
    doi = Column(String(200))
    url = Column(String(500))
    cited_by_count = Column(Integer, default=0)
    topics = Column(Text)  # JSON string of topics/keywords
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    collections = relationship('Collection', secondary=paper_collection, back_populates='papers')


class Collection(Base):
    """User-created collections of papers."""
    __tablename__ = 'collections'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False)
    description = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    papers = relationship('Paper', secondary=paper_collection, back_populates='collections')


class StudyPlan(Base):
    """AI-generated study plans for learning objectives."""
    __tablename__ = 'study_plans'
    
    id = Column(Integer, primary_key=True)
    objective_id = Column(Integer, ForeignKey('learning_objectives.id'), nullable=False)
    plan_content = Column(Text, nullable=False)  # Markdown formatted study plan
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    objective = relationship('LearningObjective', back_populates='study_plans')


def get_lakebase_url():
    """Retrieve Lakebase URL from Databricks secrets."""
    scope = os.getenv('LAKEBASE_SECRET_SCOPE', 'database')
    key = os.getenv('LAKEBASE_SECRET_KEY', 'lakebase-url')
    
    try:
        client = WorkspaceClient()
        secret_value = client.secrets.get_secret(scope=scope, key=key)
        return base64.b64decode(secret_value.value).decode('utf-8')
    except Exception as e:
        print(f"Error retrieving Lakebase URL: {e}")
        # Fallback to environment variable for local development
        return os.getenv('LAKEBASE_URL')


def get_db_engine():
    """Create SQLAlchemy engine connected to Lakebase."""
    lakebase_url = get_lakebase_url()
    if not lakebase_url:
        raise ValueError("Lakebase URL not configured. Run setup_secrets.py first.")
    
    engine = create_engine(lakebase_url, echo=False)
    return engine


def init_db():
    """Initialize database tables."""
    engine = get_db_engine()
    Base.metadata.create_all(engine)
    return engine


def get_session():
    """Get a database session."""
    engine = get_db_engine()
    Session = sessionmaker(bind=engine)
    return Session()