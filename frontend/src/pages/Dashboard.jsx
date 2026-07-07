import React, { useEffect, useState } from 'react'
import { getFinancialHealth, listLoans, updateIncome } from '../api/endpoints'
import { useAuth } from '../context/AuthContext.jsx'

function stressBadgeClass(level) {
  const map = {
    Low: 'badge-low',
    Moderate: 'badge-moderate',
    High: 'badge-high',
    Critical: 'badge-critical',
  }
  return map[level] || 'badge-moderate'
}

function healthBadgeClass(label) {
  const map = {
    Healthy: 'badge-healthy',
    'Needs Attention': 'badge-needs',
    'At Risk': 'badge-risk',
  }
  return map[label] || 'badge-needs'
}

export default function Dashboard() {
  const { user, refreshUser } = useAuth()
  const [health, setHealth] = useState(null)
  const [loans, setLoans] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [editingIncome, setEditingIncome] = useState(false)
  const [incomeInput, setIncomeInput] = useState('')
  const [savingIncome, setSavingIncome] = useState(false)

  const loadData = async () => {
    setLoading(true)
    setError('')
    try {
      const [healthRes, loansRes] = await Promise.all([getFinancialHealth(), listLoans()])
      setHealth(healthRes.data)
      setLoans(loansRes.data)
    } catch (err) {
      setError('Could not load dashboard data. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadData()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  const handleIncomeSave = async () => {
    setSavingIncome(true)
    try {
      await updateIncome(parseFloat(incomeInput) || 0)
      await refreshUser()
      await loadData()
      setEditingIncome(false)
    } catch (err) {
      setError('Failed to update income.')
    } finally {
      setSavingIncome(false)
    }
  }

  if (loading) {
    return <div className="page"><p className="loading-text">Loading your financial dashboard...</p></div>
  }

  return (
    <div className="page">
      <div className="page-header flex-between">
        <div>
          <h1>Welcome, {user?.full_name?.split(' ')[0]}</h1>
          <p>Here's a snapshot of your financial health and debt position.</p>
        </div>
        <div>
          {!editingIncome ? (
            <button
              className="btn btn-outline"
              onClick={() => {
                setIncomeInput(String(user?.monthly_income || ''))
                setEditingIncome(true)
              }}
            >
              Update Monthly Income
            </button>
          ) : (
            <div style={{ display: 'flex', gap: 8 }}>
              <input
                type="number"
                value={incomeInput}
                onChange={(e) => setIncomeInput(e.target.value)}
                style={{ width: 140, padding: '8px 10px', borderRadius: 8, border: '1px solid #e5e7eb' }}
              />
              <button className="btn btn-primary" onClick={handleIncomeSave} disabled={savingIncome}>
                {savingIncome ? 'Saving...' : 'Save'}
              </button>
              <button className="btn btn-outline" onClick={() => setEditingIncome(false)}>
                Cancel
              </button>
            </div>
          )}
        </div>
      </div>

      {error && <div className="error-box">{error}</div>}

      {loans.length === 0 ? (
        <div className="card empty-state">
          <p>You haven't added any loans yet.</p>
          <p>Add a loan to see your financial health analysis and debt stress score.</p>
        </div>
      ) : (
        <>
          <div className="grid grid-4">
            <div className="card stat-card">
              <div className="stat-label">Monthly Income</div>
              <div className="stat-value">₹{health.monthly_income.toLocaleString()}</div>
            </div>
            <div className="card stat-card">
              <div className="stat-label">Total EMI / Month</div>
              <div className="stat-value">₹{health.total_emi.toLocaleString()}</div>
              <div className="stat-sub">{health.emi_to_income_ratio}% of income</div>
            </div>
            <div className="card stat-card">
              <div className="stat-label">Monthly Surplus</div>
              <div className="stat-value" style={{ color: health.monthly_surplus < 0 ? 'var(--danger)' : 'var(--accent)' }}>
                ₹{health.monthly_surplus.toLocaleString()}
              </div>
            </div>
            <div className="card stat-card">
              <div className="stat-label">Total Outstanding</div>
              <div className="stat-value">₹{health.total_outstanding.toLocaleString()}</div>
              <div className="stat-sub">Across {loans.length} loan(s)</div>
            </div>
          </div>

          <div className="grid grid-2 mt-24">
            <div className="card">
              <div className="section-title">Debt Stress Level</div>
              <div style={{ fontSize: 32, fontWeight: 700 }}>{health.debt_stress_score}<span style={{ fontSize: 16, color: 'var(--text-light)' }}>/100</span></div>
              <span className={`badge ${stressBadgeClass(health.debt_stress_level)}`}>
                {health.debt_stress_level} Stress
              </span>
            </div>
            <div className="card">
              <div className="section-title">Financial Health Score</div>
              <div style={{ fontSize: 32, fontWeight: 700 }}>{health.financial_health_score}<span style={{ fontSize: 16, color: 'var(--text-light)' }}>/100</span></div>
              <span className={`badge ${healthBadgeClass(health.financial_health_label)}`}>
                {health.financial_health_label}
              </span>
            </div>
          </div>

          <div className="card mt-24">
            <div className="section-title">Personalized Guidance</div>
            <ul className="guidance-list">
              {health.guidance.map((tip, idx) => (
                <li key={idx}>{tip}</li>
              ))}
            </ul>
          </div>
        </>
      )}
    </div>
  )
}
