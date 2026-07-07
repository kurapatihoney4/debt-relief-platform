import React, { useEffect, useState } from 'react'
import { listLoans, predictSettlement } from '../api/endpoints'

export default function SettlementPredictor() {
  const [loans, setLoans] = useState([])
  const [selectedLoanId, setSelectedLoanId] = useState('')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(true)
  const [predicting, setPredicting] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    listLoans()
      .then((res) => {
        setLoans(res.data)
        if (res.data.length > 0) setSelectedLoanId(String(res.data[0].id))
      })
      .catch(() => setError('Failed to load loans.'))
      .finally(() => setLoading(false))
  }, [])

  const handlePredict = async () => {
    if (!selectedLoanId) return
    setError('')
    setPredicting(true)
    setResult(null)
    try {
      const res = await predictSettlement(parseInt(selectedLoanId, 10))
      setResult(res.data)
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to generate settlement recommendation.')
    } finally {
      setPredicting(false)
    }
  }

  const selectedLoan = loans.find((l) => String(l.id) === selectedLoanId)

  return (
    <div className="page">
      <div className="page-header">
        <h1>AI Settlement Predictor</h1>
        <p>Get a personalized settlement recommendation based on your financial profile.</p>
      </div>

      {error && <div className="error-box">{error}</div>}

      {loading ? (
        <p className="loading-text">Loading...</p>
      ) : loans.length === 0 ? (
        <div className="card empty-state">Add a loan first from the "Loans" page to generate a settlement prediction.</div>
      ) : (
        <>
          <div className="card">
            <div className="form-group">
              <label>Select Loan Account</label>
              <select value={selectedLoanId} onChange={(e) => setSelectedLoanId(e.target.value)}>
                {loans.map((loan) => (
                  <option key={loan.id} value={loan.id}>
                    {loan.lender_name} — {loan.loan_type} (₹{loan.outstanding_amount.toLocaleString()} outstanding)
                  </option>
                ))}
              </select>
            </div>
            <button className="btn btn-primary" onClick={handlePredict} disabled={predicting}>
              {predicting ? 'Analyzing...' : 'Generate Settlement Recommendation'}
            </button>
          </div>

          {result && (
            <div className="grid grid-2 mt-24">
              <div className="card stat-card">
                <div className="stat-label">Recommended Settlement</div>
                <div className="stat-value">₹{result.recommended_settlement_amount.toLocaleString()}</div>
                <div className="stat-sub">
                  {result.recommended_settlement_percentage}% of ₹{selectedLoan?.outstanding_amount.toLocaleString()} outstanding
                </div>
              </div>
              <div className="card stat-card">
                <div className="stat-label">Debt Stress Level</div>
                <div className="stat-value">{result.debt_stress_score}/100</div>
                <span className={`badge badge-${result.debt_stress_level.toLowerCase()}`}>
                  {result.debt_stress_level}
                </span>
              </div>
              <div className="card stat-card">
                <div className="stat-label">Monthly Surplus</div>
                <div className="stat-value" style={{ color: result.monthly_surplus < 0 ? 'var(--danger)' : 'var(--accent)' }}>
                  ₹{result.monthly_surplus.toLocaleString()}
                </div>
              </div>
              <div className="card stat-card">
                <div className="stat-label">Financial Health</div>
                <div className="stat-value">{result.financial_health_score}/100</div>
                <div className="stat-sub">{result.financial_health_label}</div>
              </div>
              <div className="card" style={{ gridColumn: '1 / -1' }}>
                <div className="section-title">Recommendation Notes</div>
                <p style={{ fontSize: 14, lineHeight: 1.6 }}>{result.notes}</p>
              </div>
            </div>
          )}
        </>
      )}
    </div>
  )
}
