import { useState, useEffect } from 'react'

const METRIC_DISPLAY = {
  quality_score: 'Quality Score (NCQA)',
  medicaid_members: 'Medicaid Member Count',
  member_count: 'Total Member Count',
  states_served: 'States Served',
  states_list: 'States List',
  hedis_rating: 'HEDIS / Quality Rating',
  covered_services: 'Covered Services',
  total_revenue: 'Total Revenue',
  medicaid_revenue: 'Medicaid Revenue',
  medical_care_ratio: 'Medical Care Ratio',
  health_benefits_ratio: 'Health Benefits Ratio',
  medicaid_revenue_concentration: 'Medicaid Focus (%)',
  wellcare_brand_note: 'WellCare Brand Relationship',
}

const COMPARISON_METRICS = [
  'quality_score',
  'medicaid_members',
  'states_served',
  'covered_services',
  'hedis_rating',
]

function App() {
  const [comparison, setComparison] = useState(null)
  const [scores, setScores] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [refreshing, setRefreshing] = useState(false)

  const fetchData = async () => {
    try {
      setLoading(true)
      setError(null)
      const [compRes, scoreRes] = await Promise.all([
        fetch('/api/comparison'),
        fetch('/api/scores'),
      ])
      if (!compRes.ok || !scoreRes.ok) throw new Error('Failed to fetch data')
      const compData = await compRes.json()
      const scoreData = await scoreRes.json()
      setComparison(compData)
      setScores(scoreData)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const handleRefresh = async () => {
    try {
      setRefreshing(true)
      const res = await fetch('/api/refresh', { method: 'POST' })
      if (!res.ok) throw new Error('Refresh failed')
      await fetchData()
    } catch (err) {
      setError(err.message)
    } finally {
      setRefreshing(false)
    }
  }

  useEffect(() => { fetchData() }, [])

  if (loading) return <div className="loading">Loading comparison data...</div>
  if (error) return <div className="error">Error: {error}</div>
  if (!comparison || !scores) return <div className="error">No data available</div>

  const molinaMetrics = {}
  comparison.molina.metrics.forEach(m => { molinaMetrics[m.metric_name] = m })
  const centeneMetrics = {}
  comparison.centene.metrics.forEach(m => { centeneMetrics[m.metric_name] = m })

  return (
    <div className="app">
      <header>
        <h1>Medicaid Managed Care Payor Comparison</h1>
        <p>
          Side-by-side comparison of Molina Healthcare and Centene Corporation
          (WellCare) using real publicly available data from SEC filings, NCQA ratings,
          KFF reports, and official company sources.
        </p>
      </header>

      {/* Winner Banner */}
      {scores.winner !== 'Tie' && (
        <div className="winner-banner">
          <h2>Better-Performing Payor</h2>
          <div className="score-display">{scores.winner}</div>
          <div className="explanation">{scores.explanation}</div>
        </div>
      )}

      {/* Composite Score Cards */}
      <h2 className="section-title">Composite Scores</h2>
      <div className="score-cards">
        <div className={`score-card molina ${scores.winner === 'Molina Healthcare' ? 'winner' : ''}`}>
          <h3>Molina Healthcare</h3>
          <div className="composite">{scores.molina.composite_score.toFixed(2)}</div>
          <div className="out-of">out of {scores.molina.max_possible_score}</div>
          {scores.winner === 'Molina Healthcare' && (
            <span className="winner-badge">BETTER PERFORMER</span>
          )}
        </div>
        <div className={`score-card centene ${scores.winner === 'Centene Corporation' ? 'winner' : ''}`}>
          <h3>Centene / WellCare</h3>
          <div className="composite">{scores.centene.composite_score.toFixed(2)}</div>
          <div className="out-of">out of {scores.centene.max_possible_score}</div>
          {scores.winner === 'Centene Corporation' && (
            <span className="winner-badge">BETTER PERFORMER</span>
          )}
        </div>
      </div>

      {/* Side-by-Side Comparison */}
      <h2 className="section-title">Side-by-Side Comparison</h2>
      <div className="comparison-table-wrapper">
        <table className="comparison-table">
          <thead>
            <tr>
              <th>Metric</th>
              <th className="molina-header">Molina Healthcare</th>
              <th className="centene-header">Centene / WellCare</th>
            </tr>
          </thead>
          <tbody>
            {COMPARISON_METRICS.map(metricKey => {
              const molinaM = molinaMetrics[metricKey]
              const centeneM = centeneMetrics[metricKey]
              return (
                <tr key={metricKey}>
                  <td className="metric-label">
                    {METRIC_DISPLAY[metricKey] || metricKey}
                  </td>
                  <td>
                    <MetricCell metric={molinaM} />
                  </td>
                  <td>
                    <MetricCell metric={centeneM} />
                  </td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>

      {/* Additional Metrics */}
      <h2 className="section-title">Additional Financial Metrics</h2>
      <div className="comparison-table-wrapper">
        <table className="comparison-table">
          <thead>
            <tr>
              <th>Metric</th>
              <th className="molina-header">Molina Healthcare</th>
              <th className="centene-header">Centene / WellCare</th>
            </tr>
          </thead>
          <tbody>
            {['member_count', 'total_revenue', 'medicaid_revenue', 'medical_care_ratio', 'health_benefits_ratio', 'medicaid_revenue_concentration'].map(metricKey => {
              const molinaM = molinaMetrics[metricKey]
              const centeneM = centeneMetrics[metricKey]
              if (!molinaM && !centeneM) return null
              return (
                <tr key={metricKey}>
                  <td className="metric-label">
                    {METRIC_DISPLAY[metricKey] || metricKey}
                  </td>
                  <td><MetricCell metric={molinaM} /></td>
                  <td><MetricCell metric={centeneM} /></td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>

      {/* Brand Note */}
      {comparison.centene.brand_note && (
        <div className="methodology-card">
          <h3>Note on Centene / WellCare Branding</h3>
          <p style={{ fontSize: '0.9rem', color: '#64748b' }}>
            {comparison.centene.brand_note}
          </p>
          {centeneMetrics.wellcare_brand_note && (
            <p style={{ fontSize: '0.85rem', color: '#64748b', marginTop: '8px' }}>
              {centeneMetrics.wellcare_brand_note.metric_value}
            </p>
          )}
        </div>
      )}

      {/* Scoring Breakdown */}
      <h2 className="section-title">Scoring Breakdown</h2>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '20px' }}>
        <div>
          <h3 style={{ color: 'var(--molina-color)', marginBottom: '12px' }}>Molina Healthcare</h3>
          <BreakdownTable breakdown={scores.molina.breakdown} />
        </div>
        <div>
          <h3 style={{ color: 'var(--centene-color)', marginBottom: '12px' }}>Centene / WellCare</h3>
          <BreakdownTable breakdown={scores.centene.breakdown} />
        </div>
      </div>

      {/* Methodology */}
      <h2 className="section-title">Scoring Methodology</h2>
      <div className="methodology-card">
        <h3>How Scores Are Calculated</h3>
        <p style={{ fontSize: '0.9rem', marginBottom: '12px' }}>
          {scores.methodology.description}. Each metric is normalized to a 0-100 scale
          and multiplied by its assigned weight. The composite score is the sum of all
          weighted scores. Scale: {scores.methodology.scale}.
        </p>
        <div className="formula">
          {scores.methodology.formula}
        </div>
        <h3 style={{ marginTop: '16px' }}>Metric Weights</h3>
        <ul className="weight-list">
          {Object.entries(scores.methodology.weights).map(([label, weight]) => (
            <li key={label}>
              <span>{label}</span>
              <span className="weight-value">{(weight * 100).toFixed(0)}%</span>
            </li>
          ))}
        </ul>
      </div>

      {/* Normalization Details */}
      <div className="methodology-card">
        <h3>Normalization Methods</h3>
        <ul style={{ listStyle: 'none', padding: 0 }}>
          {scores.molina.breakdown.map(item => (
            <li key={item.metric} style={{ padding: '8px 0', borderBottom: '1px solid var(--border)', fontSize: '0.85rem' }}>
              <strong>{item.label}:</strong> {item.normalization_method}
            </li>
          ))}
        </ul>
      </div>

      {/* Data Refresh */}
      <h2 className="section-title">Data Management</h2>
      <div className="methodology-card">
        <h3>Cached Data</h3>
        <p style={{ fontSize: '0.9rem', marginBottom: '12px' }}>
          Data is cached in SQLite and loaded once. Click refresh to re-load from source data.
        </p>
        <button className="refresh-btn" onClick={handleRefresh} disabled={refreshing}>
          {refreshing ? 'Refreshing...' : 'Refresh Data'}
        </button>
        <div className="refresh-info">
          Last data reflects multiple reporting periods (see individual metric dates).
        </div>
      </div>

      <footer>
        <p>
          Medicaid Managed Care Payor Comparison Dashboard. All data sourced from
          publicly available documents including SEC EDGAR filings, NCQA ratings,
          KFF reports, and official company publications. Built with FastAPI and React.
        </p>
      </footer>
    </div>
  )
}

function MetricCell({ metric }) {
  if (!metric) return <span style={{ color: '#94a3b8' }}>N/A</span>

  const truncatedValue = metric.metric_value.length > 300
    ? metric.metric_value.substring(0, 300) + '...'
    : metric.metric_value

  return (
    <div>
      <div className="metric-value">{truncatedValue}</div>
      {metric.scope && <div className="metric-scope">{metric.scope}</div>}
      {metric.data_year && <span className="data-year-tag">{metric.data_year}</span>}
      {metric.source && (
        <>
          <a
            className="source-link"
            href={metric.source.url}
            target="_blank"
            rel="noopener noreferrer"
          >
            Source: {metric.source.name}
          </a>
          {metric.source.document && (
            <div className="source-meta">Document: {metric.source.document}</div>
          )}
          {metric.source.fetched_date && (
            <div className="source-meta">
              Fetched: {new Date(metric.source.fetched_date).toLocaleDateString()}
            </div>
          )}
        </>
      )}
    </div>
  )
}

function BreakdownTable({ breakdown }) {
  return (
    <div className="comparison-table-wrapper">
      <table className="breakdown-table">
        <thead>
          <tr>
            <th>Metric</th>
            <th>Raw</th>
            <th>Normalized</th>
            <th>Weight</th>
            <th>Weighted</th>
          </tr>
        </thead>
        <tbody>
          {breakdown.map(item => (
            <tr key={item.metric}>
              <td style={{ fontWeight: 500 }}>{item.label}</td>
              <td>{typeof item.raw_value === 'number' ? item.raw_value.toLocaleString() : item.raw_value}</td>
              <td>{item.normalized_score.toFixed(2)}</td>
              <td>{(item.weight * 100).toFixed(0)}%</td>
              <td style={{ fontWeight: 600 }}>{item.weighted_score.toFixed(2)}</td>
            </tr>
          ))}
          <tr style={{ background: '#f1f5f9', fontWeight: 700 }}>
            <td colSpan={4}>Total Composite Score</td>
            <td>{breakdown.reduce((sum, i) => sum + i.weighted_score, 0).toFixed(2)}</td>
          </tr>
        </tbody>
      </table>
    </div>
  )
}

export default App
