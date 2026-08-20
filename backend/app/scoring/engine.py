"""
Composite scoring engine for Medicaid managed care payor comparison.

Methodology:
  Each payor is scored across 5 metrics. Each metric is normalized to a 0-100 scale,
  then multiplied by a weight. The composite score is the weighted sum.

Metrics and weights:
  1. Quality Score (NCQA)        — weight 0.30
  2. Medicaid Member Count       — weight 0.20
  3. States Served (Medicaid)    — weight 0.15
  4. HEDIS/Quality Rating        — weight 0.25
  5. Medicaid Focus (%)          — weight 0.10

Normalization:
  - For ratio-scale metrics (member count, states served), we normalize using
    min-max scaling relative to the two payors:
      score = (value - min) / (max - min) * 100
    The higher-value payor gets 100, the lower gets 0. When both are equal, both get 50.

  - For the NCQA quality score (1-5 scale), we normalize to a percentage of the
    maximum possible score (5.0):
      score = (value / 5.0) * 100

  - For Medicaid focus percentage, we use the raw percentage directly (already 0-100).

  - Covered services is not scored numerically because both payors offer
    substantially equivalent comprehensive Medicaid benefits as required by
    federal/state contracts. It is displayed for comparison but does not
    contribute to the composite score. Instead, the HEDIS/quality rating
    captures service delivery quality.

Winner determination:
  The payor with the higher composite score is the better performer.
  The explanation describes which metrics drove the result.
"""


def normalize_ratio(value, min_val, max_val):
    if max_val == min_val:
        return 50.0
    return ((value - min_val) / (max_val - min_val)) * 100.0


def normalize_scale(value, scale_max):
    return (value / scale_max) * 100.0


METRIC_WEIGHTS = {
    "quality_score": 0.30,
    "medicaid_members": 0.20,
    "states_served": 0.15,
    "hedis_rating": 0.25,
    "medicaid_focus": 0.10,
}

METRIC_LABELS = {
    "quality_score": "Quality Score (NCQA Medicaid Rating)",
    "medicaid_members": "Medicaid Member Count",
    "states_served": "States Served (Medicaid)",
    "hedis_rating": "HEDIS / Quality Rating (NCQA)",
    "medicaid_focus": "Medicaid Revenue Concentration",
}


def calculate_scores(molina_metrics: dict, centene_metrics: dict) -> dict:
    molina_quality = molina_metrics.get("quality_score", 0)
    centene_quality = centene_metrics.get("quality_score", 0)

    molina_members = molina_metrics.get("medicaid_members", 0)
    centene_members = centene_metrics.get("medicaid_members", 0)

    molina_states = molina_metrics.get("states_served", 0)
    centene_states = centene_metrics.get("states_served", 0)

    molina_hedis = molina_metrics.get("hedis_rating", 0)
    centene_hedis = centene_metrics.get("hedis_rating", 0)

    molina_focus = molina_metrics.get("medicaid_focus", 0)
    centene_focus = centene_metrics.get("medicaid_focus", 0)

    molina_scores = {}
    centene_scores = {}

    molina_scores["quality_score"] = {
        "raw_value": molina_quality,
        "normalized": normalize_scale(molina_quality, 5.0),
        "method": "Percentage of maximum NCQA scale (5.0): (value / 5.0) × 100",
    }
    centene_scores["quality_score"] = {
        "raw_value": centene_quality,
        "normalized": normalize_scale(centene_quality, 5.0),
        "method": "Percentage of maximum NCQA scale (5.0): (value / 5.0) × 100",
    }

    min_m = min(molina_members, centene_members)
    max_m = max(molina_members, centene_members)
    molina_scores["medicaid_members"] = {
        "raw_value": molina_members,
        "normalized": normalize_ratio(molina_members, min_m, max_m),
        "method": f"Min-max scaling: (value - {min_m:,.0f}) / ({max_m:,.0f} - {min_m:,.0f}) × 100",
    }
    centene_scores["medicaid_members"] = {
        "raw_value": centene_members,
        "normalized": normalize_ratio(centene_members, min_m, max_m),
        "method": f"Min-max scaling: (value - {min_m:,.0f}) / ({max_m:,.0f} - {min_m:,.0f}) × 100",
    }

    min_s = min(molina_states, centene_states)
    max_s = max(molina_states, centene_states)
    molina_scores["states_served"] = {
        "raw_value": molina_states,
        "normalized": normalize_ratio(molina_states, min_s, max_s),
        "method": f"Min-max scaling: (value - {min_s}) / ({max_s} - {min_s}) × 100",
    }
    centene_scores["states_served"] = {
        "raw_value": centene_states,
        "normalized": normalize_ratio(centene_states, min_s, max_s),
        "method": f"Min-max scaling: (value - {min_s}) / ({max_s} - {min_s}) × 100",
    }

    molina_scores["hedis_rating"] = {
        "raw_value": molina_hedis,
        "normalized": normalize_scale(molina_hedis, 5.0),
        "method": "Percentage of maximum NCQA scale (5.0): (value / 5.0) × 100",
    }
    centene_scores["hedis_rating"] = {
        "raw_value": centene_hedis,
        "normalized": normalize_scale(centene_hedis, 5.0),
        "method": "Percentage of maximum NCQA scale (5.0): (value / 5.0) × 100",
    }

    molina_scores["medicaid_focus"] = {
        "raw_value": molina_focus,
        "normalized": molina_focus,
        "method": "Direct percentage (already 0-100 scale)",
    }
    centene_scores["medicaid_focus"] = {
        "raw_value": centene_focus,
        "normalized": centene_focus,
        "method": "Direct percentage (already 0-100 scale)",
    }

    molina_composite = 0
    centene_composite = 0
    molina_breakdown = []
    centene_breakdown = []

    for metric, weight in METRIC_WEIGHTS.items():
        m_norm = molina_scores[metric]["normalized"]
        c_norm = centene_scores[metric]["normalized"]
        m_weighted = m_norm * weight
        c_weighted = c_norm * weight
        molina_composite += m_weighted
        centene_composite += c_weighted

        molina_breakdown.append({
            "metric": metric,
            "label": METRIC_LABELS[metric],
            "raw_value": molina_scores[metric]["raw_value"],
            "normalized_score": round(m_norm, 2),
            "weight": weight,
            "weighted_score": round(m_weighted, 2),
            "normalization_method": molina_scores[metric]["method"],
        })
        centene_breakdown.append({
            "metric": metric,
            "label": METRIC_LABELS[metric],
            "raw_value": centene_scores[metric]["raw_value"],
            "normalized_score": round(c_norm, 2),
            "weight": weight,
            "weighted_score": round(c_weighted, 2),
            "normalization_method": centene_scores[metric]["method"],
        })

    molina_composite = round(molina_composite, 2)
    centene_composite = round(centene_composite, 2)

    if molina_composite > centene_composite:
        winner = "Molina Healthcare"
        explanation = _build_explanation("Molina Healthcare", "Centene Corporation",
                                        molina_composite, centene_composite,
                                        molina_breakdown, centene_breakdown)
    elif centene_composite > molina_composite:
        winner = "Centene Corporation"
        explanation = _build_explanation("Centene Corporation", "Molina Healthcare",
                                        centene_composite, molina_composite,
                                        centene_breakdown, molina_breakdown)
    else:
        winner = "Tie"
        explanation = "Both payors achieved identical composite scores."

    return {
        "molina": {
            "payor_name": "Molina Healthcare",
            "composite_score": molina_composite,
            "max_possible_score": 100.0,
            "breakdown": molina_breakdown,
        },
        "centene": {
            "payor_name": "Centene Corporation",
            "composite_score": centene_composite,
            "max_possible_score": 100.0,
            "breakdown": centene_breakdown,
        },
        "winner": winner,
        "explanation": explanation,
        "methodology": {
            "description": "Weighted composite score across 5 normalized metrics",
            "formula": "Composite = Σ(normalized_score_i × weight_i) for i in metrics",
            "scale": "0-100 (higher is better)",
            "weights": {METRIC_LABELS[k]: v for k, v in METRIC_WEIGHTS.items()},
        },
    }


def _build_explanation(winner_name, loser_name, winner_score, loser_score,
                       winner_breakdown, loser_breakdown):
    advantages = []
    for wb, lb in zip(winner_breakdown, loser_breakdown):
        diff = wb["weighted_score"] - lb["weighted_score"]
        if diff > 0.5:
            advantages.append(f"{wb['label']} (+{diff:.1f} points)")

    parts = [
        f"{winner_name} outperforms {loser_name} with a composite score of "
        f"{winner_score:.2f} vs {loser_score:.2f} (out of 100).",
    ]
    if advantages:
        parts.append(f"Key advantages: {'; '.join(advantages)}.")

    return " ".join(parts)
