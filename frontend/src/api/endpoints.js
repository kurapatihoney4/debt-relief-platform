import api from './client'

// ---------- Auth ----------
export const registerUser = (data) => api.post('/api/auth/register', data)

export const loginUser = (email, password) => {
  const form = new URLSearchParams()
  form.append('username', email)
  form.append('password', password)
  return api.post('/api/auth/login', form, {
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
  })
}

export const getMe = () => api.get('/api/auth/me')
export const updateIncome = (monthly_income) =>
  api.patch('/api/auth/me/income', { monthly_income })

// ---------- Loans ----------
export const createLoan = (data) => api.post('/api/loans/', data)
export const listLoans = () => api.get('/api/loans/')
export const getLoan = (id) => api.get(`/api/loans/${id}`)
export const updateLoan = (id, data) => api.put(`/api/loans/${id}`, data)
export const deleteLoan = (id) => api.delete(`/api/loans/${id}`)

// ---------- Financial Health ----------
export const getFinancialHealth = () => api.get('/api/financial/health')

// ---------- Settlement ----------
export const predictSettlement = (loan_id) =>
  api.post('/api/settlement/predict', { loan_id })
export const getSettlementsForLoan = (loan_id) =>
  api.get(`/api/settlement/loan/${loan_id}`)

// ---------- Negotiation ----------
export const generateNegotiation = (loan_id, tone, target_settlement_percentage) =>
  api.post('/api/negotiation/generate', {
    loan_id,
    tone,
    target_settlement_percentage: target_settlement_percentage || null,
  })
export const getNegotiationHistoryForLoan = (loan_id) =>
  api.get(`/api/negotiation/loan/${loan_id}`)
export const getAllNegotiationHistory = () => api.get('/api/negotiation/history')
