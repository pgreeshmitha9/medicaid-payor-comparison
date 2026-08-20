from sqlalchemy import Column, Integer, String, Float, Text, DateTime
from datetime import datetime, timezone
from ..database.db import Base


class PayorMetric(Base):
    __tablename__ = "payor_metrics"

    id = Column(Integer, primary_key=True, autoincrement=True)
    payor_name = Column(String(100), nullable=False, index=True)
    metric_name = Column(String(100), nullable=False)
    metric_value = Column(Text, nullable=False)
    numeric_value = Column(Float, nullable=True)
    unit = Column(String(50), nullable=True)
    data_year = Column(String(20), nullable=True)
    scope = Column(String(200), nullable=True)
    source_name = Column(String(500), nullable=False)
    source_url = Column(String(1000), nullable=False)
    source_document = Column(String(500), nullable=True)
    fetched_date = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc),
                        onupdate=lambda: datetime.now(timezone.utc))


class ScoringResult(Base):
    __tablename__ = "scoring_results"

    id = Column(Integer, primary_key=True, autoincrement=True)
    payor_name = Column(String(100), nullable=False, index=True)
    metric_name = Column(String(100), nullable=False)
    raw_value = Column(Float, nullable=True)
    normalized_score = Column(Float, nullable=False)
    weight = Column(Float, nullable=False)
    weighted_score = Column(Float, nullable=False)
    normalization_method = Column(Text, nullable=True)
    calculated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class CompositeScore(Base):
    __tablename__ = "composite_scores"

    id = Column(Integer, primary_key=True, autoincrement=True)
    payor_name = Column(String(100), nullable=False, unique=True)
    composite_score = Column(Float, nullable=False)
    is_winner = Column(Integer, default=0)
    explanation = Column(Text, nullable=True)
    calculated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
