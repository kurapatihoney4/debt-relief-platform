import React, { useEffect, useState } from 'react'
import { getAllNegotiationHistory, listLoans } from '../api/endpoints'

export default function History() {
  const [history, setHistory] = useState([])
  const [loans, setLoans] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [expandedId, setExpandedId] = useState(null)

  useEffect(() => {
    Promise.all([getAllNegotiationHistory(), listLoans()])
      .then(([histRes, loansRes]) => {
        setHistory(histRes.data)
        setLoans(loansRes.data)
      })
      .catch(() => setError('Failed to load negotiation history.'))
      .finally(() => setLoading(false))
  }, [])

  const loanLabel = (loanId) => {
    const loan = loans.find((l) => l.id === loanId)
    return loan ? `${loan.lender_name} — ${loan.loan_type}` : `Loan #${loanId}`
  }

  return (
    <div className="page">
      <div className="page-header">
        <h1>AI Negotiation History</h1>
        <p>All previously generated negotiation strategies and letters, across your loan accounts.</p>
      </div>

      {error && <div className="error-box">{error}</div>}

      {loading ? (
        <p className="loading-text">Loading history...</p>
      ) : history.length === 0 ? (
        <div className="card empty-state">
          No negotiation letters generated yet. Visit "AI Negotiation" to create your first one.
        </div>
      ) : (
        <div className="grid" style={{ gridTemplateColumns: '1fr', gap: 14 }}>
          {history.map((item) => (
            <div className="card" key={item.id}>
              <div className="flex-between">
                <div>
                  <div style={{ fontWeight: 700 }}>{loanLabel(item.loan_id)}</div>
                  <div style={{ fontSize: 12, color: 'var(--text-light)' }}>
                    {new Date(item.created_at).toLocaleString()} · Tone: {item.tone}
                  </div>
                </div>
                <span className={`badge ${item.generated_by === 'gemini' ? 'badge-gemini' : 'badge-rule'}`}>
                  {item.generated_by === 'gemini' ? 'Gemini AI' : 'Rule-based'}
                </span>
              </div>

              <button
                className="btn btn-outline mt-16"
                onClick={() => setExpandedId(expandedId === item.id ? null : item.id)}
              >
                {expandedId === item.id ? 'Hide Letter' : 'View Letter'}
              </button>

              {expandedId === item.id && (
                <>
                  <p style={{ fontSize: 13, marginTop: 14, whiteSpace: 'pre-wrap' }}>
                    <strong>Strategy:</strong>{'\n'}{item.strategy_summary}
                  </p>
                  <div className="letter-box mt-16">{item.letter_content}</div>
                </>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
