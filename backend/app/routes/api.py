from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from ..database.db import get_db
from ..services.data_service import (
    get_comparison_data,
    get_scores,
    get_citations,
    load_data,
)

router = APIRouter(prefix="/api", tags=["comparison"])


@router.get("/comparison")
def comparison(db: Session = Depends(get_db)):
    """Get side-by-side comparison data for both payors with all metrics and sources."""
    return get_comparison_data(db)


@router.get("/scores")
def scores(db: Session = Depends(get_db)):
    """Get composite scores, individual metric scores, weights, and winner determination."""
    return get_scores(db)


@router.get("/citations")
def citations(db: Session = Depends(get_db)):
    """Get all source citations for every data point."""
    return get_citations(db)


@router.post("/refresh")
def refresh(db: Session = Depends(get_db)):
    """Force refresh all cached data and recalculate scores."""
    result = load_data(db, force_refresh=True)
    return result


@router.get("/health")
def health():
    """Health check endpoint."""
    return {"status": "ok"}
