"""
Database models and connection utilities for the Smart-Switch LLM Gateway.
"""
from sqlalchemy import create_engine, Column, Integer, String, Float, Text, TIMESTAMP
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.sql import func
from contextlib import contextmanager
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Database configuration
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./smart_router.db")

# SQLAlchemy setup
# SQLite-specific configuration (no connection pooling needed)
if DATABASE_URL.startswith("sqlite"):
    engine = create_engine(
        DATABASE_URL,
        connect_args={"check_same_thread": False},  # Required for SQLite with FastAPI
        echo=False  # Set to True for SQL query logging during development
    )
else:
    # PostgreSQL configuration with connection pooling
    engine = create_engine(
        DATABASE_URL,
        pool_size=10,
        max_overflow=20,
        pool_pre_ping=True,  # Enable connection health checks
        echo=False
    )

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class RequestLog(Base):
    """
    Model for logging all LLM routing requests and their metrics.
    
    Tracks prompt complexity, routing decisions, token usage, costs, and latency
    for observability and cost analysis.
    """
    __tablename__ = "request_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(TIMESTAMP(timezone=True), server_default=func.now(), nullable=False)
    prompt_text = Column(Text, nullable=False)
    complexity_score = Column(Integer, nullable=False)  # 1=Easy, 2=Medium, 3=Hard
    selected_model = Column(String(50), nullable=False)
    tokens_in = Column(Integer, nullable=False)
    tokens_out = Column(Integer, nullable=False)
    actual_cost = Column(Float, nullable=False)
    savings_vs_premium = Column(Float, nullable=False)  # Cost difference vs GPT-4
    latency_ms = Column(Float, nullable=False)
    
    def __repr__(self):
        return (f"<RequestLog(id={self.id}, model={self.selected_model}, "
                f"complexity={self.complexity_score}, cost=${self.actual_cost:.4f})>")


def init_db():
    """
    Initialize the database by creating all tables.
    Should be called on application startup.
    """
    Base.metadata.create_all(bind=engine)


@contextmanager
def get_db():
    """
    Context manager for database sessions.
    Ensures proper session cleanup and error handling.
    
    Usage:
        with get_db() as db:
            db.query(RequestLog).all()
    """
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()


def get_db_session():
    """
    Dependency for FastAPI route handlers.
    Provides a database session that automatically closes after the request.
    
    Usage:
        @app.get("/endpoint")
        def endpoint(db: Session = Depends(get_db_session)):
            ...
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
