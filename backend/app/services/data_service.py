from datetime import datetime, timezone
from sqlalchemy.orm import Session
from ..models.payor import PayorMetric, ScoringResult, CompositeScore
from ..data_sources.payor_data import get_all_payor_data
from ..scoring.engine import calculate_scores


def is_data_loaded(db: Session) -> bool:
    return db.query(PayorMetric).count() > 0


def load_data(db: Session, force_refresh: bool = False):
    if force_refresh:
        db.query(PayorMetric).delete()
        db.query(ScoringResult).delete()
        db.query(CompositeScore).delete()
        db.commit()

    if is_data_loaded(db) and not force_refresh:
        return {"status": "cached", "message": "Data already loaded from cache"}

    all_data = get_all_payor_data()
    for item in all_data:
        metric = PayorMetric(
            payor_name=item["payor_name"],
            metric_name=item["metric_name"],
            metric_value=item["metric_value"],
            numeric_value=item.get("numeric_value"),
            unit=item.get("unit"),
            data_year=item.get("data_year"),
            scope=item.get("scope"),
            source_name=item["source_name"],
            source_url=item["source_url"],
            source_document=item.get("source_document"),
            fetched_date=item.get("fetched_date", datetime.now(timezone.utc)),
        )
        db.add(metric)
    db.commit()

    _calculate_and_store_scores(db)
    return {"status": "loaded", "message": f"Loaded {len(all_data)} data points and calculated scores"}


def _calculate_and_store_scores(db: Session):
    db.query(ScoringResult).delete()
    db.query(CompositeScore).delete()

    molina_metrics = _extract_numeric_metrics(db, "Molina Healthcare")
    centene_metrics = _extract_numeric_metrics(db, "Centene Corporation")

    results = calculate_scores(molina_metrics, centene_metrics)

    for payor_key in ["molina", "centene"]:
        payor_data = results[payor_key]
        for item in payor_data["breakdown"]:
            sr = ScoringResult(
                payor_name=payor_data["payor_name"],
                metric_name=item["metric"],
                raw_value=item["raw_value"],
                normalized_score=item["normalized_score"],
                weight=item["weight"],
                weighted_score=item["weighted_score"],
                normalization_method=item["normalization_method"],
            )
            db.add(sr)

        cs = CompositeScore(
            payor_name=payor_data["payor_name"],
            composite_score=payor_data["composite_score"],
            is_winner=1 if payor_data["payor_name"] == results["winner"] else 0,
            explanation=results["explanation"],
        )
        db.add(cs)

    db.commit()


def _extract_numeric_metrics(db: Session, payor_name: str) -> dict:
    metrics = db.query(PayorMetric).filter(PayorMetric.payor_name == payor_name).all()
    result = {}
    for m in metrics:
        if m.metric_name == "quality_score" and m.numeric_value is not None:
            result["quality_score"] = m.numeric_value
        elif m.metric_name == "medicaid_members" and m.numeric_value is not None:
            result["medicaid_members"] = m.numeric_value
        elif m.metric_name == "states_served" and m.numeric_value is not None:
            result["states_served"] = m.numeric_value
        elif m.metric_name == "hedis_rating" and m.numeric_value is not None:
            result["hedis_rating"] = m.numeric_value
        elif m.metric_name == "medicaid_revenue_concentration" and m.numeric_value is not None:
            result["medicaid_focus"] = m.numeric_value
    return result


def get_comparison_data(db: Session) -> dict:
    load_data(db)

    molina_metrics = db.query(PayorMetric).filter(
        PayorMetric.payor_name == "Molina Healthcare"
    ).all()
    centene_metrics = db.query(PayorMetric).filter(
        PayorMetric.payor_name == "Centene Corporation"
    ).all()

    def format_metrics(metrics):
        result = []
        for m in metrics:
            result.append({
                "metric_name": m.metric_name,
                "metric_value": m.metric_value,
                "numeric_value": m.numeric_value,
                "unit": m.unit,
                "data_year": m.data_year,
                "scope": m.scope,
                "source": {
                    "name": m.source_name,
                    "url": m.source_url,
                    "document": m.source_document,
                    "fetched_date": m.fetched_date.isoformat() if m.fetched_date else None,
                },
            })
        return result

    return {
        "molina": {
            "payor_name": "Molina Healthcare",
            "metrics": format_metrics(molina_metrics),
        },
        "centene": {
            "payor_name": "Centene Corporation",
            "brand_note": "Centene operates Medicaid plans under various state-specific subsidiary brands. WellCare is primarily Centene's Medicare/Medicare PDP brand.",
            "metrics": format_metrics(centene_metrics),
        },
    }


def get_scores(db: Session) -> dict:
    load_data(db)

    molina_metrics = _extract_numeric_metrics(db, "Molina Healthcare")
    centene_metrics = _extract_numeric_metrics(db, "Centene Corporation")
    return calculate_scores(molina_metrics, centene_metrics)


def get_citations(db: Session) -> dict:
    load_data(db)

    all_metrics = db.query(PayorMetric).all()
    citations = []
    for m in all_metrics:
        citations.append({
            "payor_name": m.payor_name,
            "metric_name": m.metric_name,
            "metric_value": m.metric_value,
            "data_year": m.data_year,
            "scope": m.scope,
            "source_name": m.source_name,
            "source_url": m.source_url,
            "source_document": m.source_document,
            "fetched_date": m.fetched_date.isoformat() if m.fetched_date else None,
        })
    return {"citations": citations}
