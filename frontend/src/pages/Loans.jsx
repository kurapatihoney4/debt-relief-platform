import React, { useEffect, useState } from 'react'
import { createLoan, listLoans, deleteLoan } from '../api/endpoints'

const emptyForm = {
  lender_name: '',
  loan_type: 'Personal Loan',
  outstanding_amount: '',
  emi_amount: '',
  overdue_months: '',
  interest_rate: '',
}

export default function Loans() {
  const [loans, setLoans] = useState([])
  const [form, setForm] = useState(emptyForm)
  const [loading, setLoading] = useState(true)
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')
  const [showForm, setShowForm] = useState(false)

  const loadLoans = async () => {
    setLoading(true)
    try {
      const res = await listLoans()
      setLoans(res.data)
    } catch (err) {
      setError('Failed to load loans.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadLoans()
  }, [])

  const handleChange = (e) => setForm({ ...form, [e.target.name]: e.target.value })

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setSubmitting(true)
    try {
      await createLoan({
        lender_name: form.lender_name,
        loan_type: form.loan_type,
        outstanding_amount: parseFloat(form.outstanding_amount),
        emi_amount: parseFloat(form.emi_amount),
        overdue_months: parseInt(form.overdue_months || '0', 10),
        interest_rate: parseFloat(form.interest_rate || '0'),
      })
      setForm(emptyForm)
      setShowForm(false)
      await loadLoans()
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to add loan. Please check the values.')
    } finally {
      setSubmitting(false)
    }
  }

  const handleDelete = async (id) => {
    if (!window.confirm('Remove this loan account? This will also remove its settlement and negotiation history.')) return
    try {
      await deleteLoan(id)
      await loadLoans()
    } catch (err) {
      setError('Failed to delete loan.')
    }
  }

  return (
    <div className="page">
      <div className="page-header flex-between">
        <div>
          <h1>Your Loan Accounts</h1>
          <p>Add and manage the loans you'd like to analyze or negotiate.</p>
        </div>
        <button className="btn btn-primary" onClick={() => setShowForm(!showForm)}>
          {showForm ? 'Cancel' : '+ Add Loan'}
        </button>
      </div>

      {error && <div className="error-box">{error}</div>}

      {showForm && (
        <div className="card mt-16">
          <div className="section-title">New Loan Details</div>
          <form onSubmit={handleSubmit}>
            <div className="form-row">
              <div className="form-group">
                <label>Lender Name</label>
                <input name="lender_name" value={form.lender_name} onChange={handleChange} placeholder="e.g. HDFC Bank" required />
              </div>
              <div className="form-group">
                <label>Loan Type</label>
                <select name="loan_type" value={form.loan_type} onChange={handleChange}>
                  <option>Personal Loan</option>
                  <option>Credit Card</option>
                  <option>Auto Loan</option>
                  <option>Home Loan</option>
                  <option>Education Loan</option>
                  <option>Other</option>
                </select>
              </div>
            </div>
            <div className="form-row">
              <div className="form-group">
                <label>Outstanding Amount (₹)</label>
                <input type="number" name="outstanding_amount" value={form.outstanding_amount} onChange={handleChange} min="1" required />
              </div>
              <div className="form-group">
                <label>Monthly EMI (₹)</label>
                <input type="number" name="emi_amount" value={form.emi_amount} onChange={handleChange} min="0" required />
              </div>
            </div>
            <div className="form-row">
              <div className="form-group">
                <label>Overdue Duration (months)</label>
                <input type="number" name="overdue_months" value={form.overdue_months} onChange={handleChange} min="0" placeholder="0" />
              </div>
              <div className="form-group">
                <label>Interest Rate (% p.a.)</label>
                <input type="number" step="0.1" name="interest_rate" value={form.interest_rate} onChange={handleChange} min="0" placeholder="0" />
              </div>
            </div>
            <button className="btn btn-primary" disabled={submitting}>
              {submitting ? 'Saving...' : 'Save Loan'}
            </button>
          </form>
        </div>
      )}

      <div className="card mt-24">
        {loading ? (
          <p className="loading-text">Loading loans...</p>
        ) : loans.length === 0 ? (
          <div className="empty-state">No loans added yet. Click "+ Add Loan" to get started.</div>
        ) : (
          <table className="data-table">
            <thead>
              <tr>
                <th>Lender</th>
                <th>Type</th>
                <th>Outstanding</th>
                <th>EMI</th>
                <th>Overdue</th>
                <th>Interest</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              {loans.map((loan) => (
                <tr key={loan.id}>
                  <td>{loan.lender_name}</td>
                  <td>{loan.loan_type}</td>
                  <td>₹{loan.outstanding_amount.toLocaleString()}</td>
                  <td>₹{loan.emi_amount.toLocaleString()}</td>
                  <td>{loan.overdue_months} mo</td>
                  <td>{loan.interest_rate}%</td>
                  <td>
                    <button className="btn btn-danger" style={{ padding: '6px 12px', fontSize: 12 }} onClick={() => handleDelete(loan.id)}>
                      Delete
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  )
}
