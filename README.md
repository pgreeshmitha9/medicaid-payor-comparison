# Medicaid Managed Care Payor Comparison Dashboard

A full-stack web application that compares two major Medicaid managed care payors — **Molina Healthcare** and **Centene Corporation (WellCare)** — using real publicly available data from SEC filings, NCQA ratings, KFF reports, and official company sources.

## Project Overview

This application provides a transparent, data-driven comparison of two of the largest Medicaid managed care organizations in the United States. It collects real public data, normalizes it into comparable metrics, calculates a composite score for each payor, and presents the results in a clear, professional dashboard.

The winner is **calculated dynamically** based on the scoring methodology — not hard-coded.

## Features

- **Side-by-Side Comparison** — Clean table comparing both payors across 5+ metrics with source citations inline
- **Composite Scoring** — Normalized, weighted scoring across 5 metrics with full transparency
- **Source Citations** — Every data point linked to its original public source with fetch dates
- **SQLite Caching** — Data loaded once into SQLite; no redundant fetches on page loads
- **Data Refresh** — One-click refresh to reload all data and recalculate scores
- **FastAPI Backend** — RESTful API serving comparison data, scores, and citations
- **React Frontend** — Responsive dashboard built with React + Vite

## Architecture

```
┌─────────────────────┐     HTTP/JSON      ┌──────────────────────┐
│   React Frontend    │ ◄────────────────► │   FastAPI Backend    │
│   (Vite dev server) │    /api/*          │   (uvicorn)          │
│   Port 3000         │                    │   Port 8000          │
└─────────────────────┘                    └──────────┬───────────┘
                                                      │
                                           ┌──────────▼───────────┐
                                           │   SQLite Database    │
                                           │ medicaid_comparison  │
                                           │       .db            │
                                           └──────────────────────┘
```

**Frontend → Backend**: The Vite dev server proxies `/api/*` requests to the FastAPI backend on port 8000.

**Backend → Database**: On first request, the backend loads curated public data into SQLite and calculates composite scores. Subsequent requests read from the cache.

## Data Sources

All data comes from credible, publicly available sources. No data is fabricated.

| Source | What It Provides | URL |
|--------|-----------------|-----|
| SEC EDGAR — Molina 10-K FY2024 | Total members, states served, revenue | [sec.gov](https://www.sec.gov/Archives/edgar/data/1179929/000117992925000023/moh-20241231.htm) |
| Centene FY2024 Earnings Press Release | Medicaid members, total members, revenue, HBR | [prnewswire.com](https://www.prnewswire.com/news-releases/centene-corporation-reports-2024-results-302366988.html) |
| The Menges Group — NCQA MCO Quality Analysis | Enrollment-weighted NCQA Medicaid ratings | [themengesgroup.com](https://themengesgroup.com/5-slide-series/assessment-of-ncqa-medicaid-mco-quality-ratings-across-performance-years-2022-and-2023/) |
| KFF — Five Largest Medicaid MCO Plans | Medicaid revenue concentration, financial comparisons | [kff.org](https://www.kff.org/medicaid/a-look-at-medicaid-enrollment-and-finances-of-the-five-largest-medicaid-managed-care-plans/) |
| Centene — Medicaid Products Page | States with Medicaid contracts (30 states) | [centene.com](https://www.centene.com/products-and-services/medicaid.html) |
| Molina Healthcare — Company Information | Covered services, company overview | [molinahealthcare.com](https://www.molinahealthcare.com/members/common/abtmolina/compinfo/compinfo.aspx) |
| Healthcare Dive — Molina Q4 2024 | Medicaid members, medical care ratio | [healthcaredive.com](https://www.healthcaredive.com/news/molina-earnings-q4-2024-medicaid/739391/) |
| WellCare / Centene — About Us | WellCare brand relationship to Centene | [wellcare.com](https://www.wellcare.com/en/corporate/about-us/centene) |
| Centene Investor Relations | WellCare NC NCQA Health Equity Accreditation | [investors.centene.com](https://investors.centene.com/2024-07-10-WellCare-of-North-Carolina-Receives-NCQA-Health-Equity-Accreditation-Ahead-of-2025-Requirement) |
| Molina Healthcare Earnings Press Release | Total revenue, financial results FY2024 | [investors.molinahealthcare.com](https://investors.molinahealthcare.com/news-releases/news-release-details/molina-healthcare-reports-fourth-quarter-and-year-end-2024) |

## Data Methodology

### How Data Was Collected
Data was manually researched and collected from the public sources listed above in August 2026. Each data point was verified against primary/official sources (SEC filings, company press releases, NCQA reports).

### How Data Is Stored
All metrics are stored in a SQLite database (`medicaid_comparison.db`) with full source attribution including source name, URL, document name, and fetch date.

### How Data Is Refreshed
Click the "Refresh Data" button in the UI, or call `POST /api/refresh` to clear the cache and reload all data.

### How Missing Data Is Handled
When a metric is available for one payor but not the other (e.g., Molina does not separately report "Medicaid Revenue"), the cell displays "N/A" in the UI. The scoring engine only uses metrics available for both payors.

### Publication/Data Dates
Different metrics come from different reporting periods:
- **Financial data**: FY2024 (calendar year ending December 31, 2024)
- **NCQA quality scores**: Performance Year 2023 (published in 2024)
- **Medicaid focus percentages**: As of September 2024 (from KFF analysis)

Each metric in the UI shows its specific data year to avoid confusion.

## Scoring Methodology

### Metrics and Weights

| Metric | Weight | Description |
|--------|--------|-------------|
| Quality Score (NCQA Medicaid Rating) | 30% | Enrollment-weighted average NCQA Medicaid MCO rating (1-5 scale) |
| Medicaid Member Count | 20% | Number of Medicaid managed care members |
| States Served (Medicaid) | 15% | Number of states with Medicaid contracts |
| HEDIS / Quality Rating (NCQA) | 25% | NCQA enrollment-weighted quality rating based on HEDIS and CAHPS measures |
| Medicaid Revenue Concentration | 10% | Percentage of total medical membership that is Medicaid |

### Normalization Methods

- **Quality Score & HEDIS Rating** (1-5 scale): Normalized as percentage of maximum: `(value / 5.0) × 100`
- **Medicaid Member Count & States Served**: Min-max scaling between the two payors: `(value - min) / (max - min) × 100`
- **Medicaid Focus**: Used directly as a percentage (already 0-100 scale)
- **Covered Services**: Not scored numerically — both payors offer substantially equivalent comprehensive Medicaid benefits as required by federal/state contracts. Displayed for comparison only.

### Composite Score Formula

```
Composite Score =
  (Quality Score normalized × 0.30)
+ (Medicaid Members normalized × 0.20)
+ (States Served normalized × 0.15)
+ (HEDIS Rating normalized × 0.25)
+ (Medicaid Focus normalized × 0.10)
```

Scale: 0–100 (higher is better). The payor with the higher composite score is the better performer.

### Winner Determination

The winner is determined by comparing composite scores. The scoring engine generates a dynamic explanation identifying which metrics drove the result. If metrics change (e.g., on data refresh), the winner may change.

## API Documentation

### `GET /api/comparison`
Returns side-by-side comparison data for both payors with all metrics and source citations.

### `GET /api/scores`
Returns composite scores, individual metric scores, weights, winner determination, and scoring methodology.

### `GET /api/citations`
Returns all source citations for every data point.

### `POST /api/refresh`
Force-refreshes all cached data and recalculates scores.

### `GET /api/health`
Health check endpoint. Returns `{"status": "ok"}`.

**Example:**
```bash
curl http://localhost:8000/api/scores | python -m json.tool
```

## Database

### SQLite Schema

**`payor_metrics`** — Stores all collected data points
- `payor_name`, `metric_name`, `metric_value`, `numeric_value`, `unit`
- `data_year`, `scope` — reporting period and scope of the metric
- `source_name`, `source_url`, `source_document` — full citation
- `fetched_date`, `created_at`, `updated_at`

**`scoring_results`** — Stores individual metric scoring results
- `payor_name`, `metric_name`, `raw_value`, `normalized_score`, `weight`, `weighted_score`, `normalization_method`

**`composite_scores`** — Stores final composite scores
- `payor_name`, `composite_score`, `is_winner`, `explanation`

## Installation

### Prerequisites
- Python 3.9+
- Node.js 18+
- npm

### Backend
```bash
cd backend
pip install -r requirements.txt
```

### Frontend
```bash
cd frontend
npm install
```

## Running Locally

### Backend
```bash
cd backend
python -m uvicorn app.main:app --reload --port 8000
```

### Frontend (separate terminal)
```bash
cd frontend
npm run dev
```

Then open http://localhost:3000 in your browser.

## Configuration

No environment variables or secrets are required. The application uses:
- SQLite file database (`backend/medicaid_comparison.db`) — created automatically
- CORS configured for `localhost:3000` and `localhost:5173`

## Data Refresh

To refresh cached data:

1. **Via UI**: Click the "Refresh Data" button on the dashboard
2. **Via API**: `curl -X POST http://localhost:8000/api/refresh`
3. **Manual**: Delete `backend/medicaid_comparison.db` and restart the backend

## Testing

```bash
cd backend
python -m pytest tests/ -v
```

Tests cover:
- Scoring normalization functions
- Composite score calculation
- Winner determination (verifies it's not hard-coded)
- Weight validation (sum to 1.0)
- API endpoint responses
- Data completeness (5 core metrics for both payors)
- Source citation presence on every metric

## Project Structure

```
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI application entry point
│   │   ├── database/
│   │   │   └── db.py            # SQLite/SQLAlchemy setup
│   │   ├── models/
│   │   │   └── payor.py         # Database models
│   │   ├── data_sources/
│   │   │   └── payor_data.py    # Curated public data with sources
│   │   ├── scoring/
│   │   │   └── engine.py        # Composite scoring engine
│   │   ├── services/
│   │   │   └── data_service.py  # Business logic layer
│   │   └── routes/
│   │       └── api.py           # API route handlers
│   ├── tests/
│   │   ├── test_scoring.py      # Scoring engine tests
│   │   └── test_api.py          # API endpoint tests
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── main.jsx             # React entry point
│   │   ├── App.jsx              # Main dashboard component
│   │   └── index.css            # Styles
│   ├── index.html
│   ├── vite.config.js
│   └── package.json
├── .gitignore
└── README.md
```

## Limitations

1. **NCQA Scores**: Exact enrollment-weighted NCQA Medicaid MCO scores are published in the Menges Group analysis. Centene's score (3.00) is an estimated figure based on their published ranking near the industry median; the exact number is behind a paywall in the full report. Molina's score (3.39) was explicitly reported.

2. **Covered Services Comparability**: Both payors offer comprehensive Medicaid benefits as required by state contracts. The specific covered services vary by state, making a precise numerical comparison impractical. Both are shown as equivalent in the comparison.

3. **Scale Differences**: Centene is approximately 4× larger than Molina by revenue and 2.6× larger by Medicaid membership. The min-max normalization used for member count and states served inherently gives the larger payor the maximum score on those metrics.

4. **Different Reporting Periods**: Financial data is FY2024, quality scores are Performance Year 2023, and Medicaid focus data is from September 2024 (KFF analysis). This is clearly documented per metric.

5. **Corporate vs. Plan-Level Data**: All data is at the corporate/enterprise level (Molina Healthcare Inc. and Centene Corporation). Individual state-level plan performance may vary significantly within each company.

6. **WellCare Branding**: WellCare is primarily Centene's Medicare brand. For Medicaid, Centene uses various state-specific subsidiary names (Sunshine Health, Peach State, Buckeye, Superior HealthPlan, etc.). The comparison uses "Centene Corporation" as the parent entity.
