import React from 'react'
import { NavLink, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext.jsx'

export default function Navbar() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  if (!user) return null

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  return (
    <nav className="navbar">
      <div className="navbar-brand">
        💡 Debt Relief AI
      </div>
      <div className="navbar-links">
        <NavLink to="/dashboard" className={({ isActive }) => (isActive ? 'active' : '')}>
          Dashboard
        </NavLink>
        <NavLink to="/loans" className={({ isActive }) => (isActive ? 'active' : '')}>
          Loans
        </NavLink>
        <NavLink to="/settlement" className={({ isActive }) => (isActive ? 'active' : '')}>
          Settlement Predictor
        </NavLink>
        <NavLink to="/negotiation" className={({ isActive }) => (isActive ? 'active' : '')}>
          AI Negotiation
        </NavLink>
        <NavLink to="/history" className={({ isActive }) => (isActive ? 'active' : '')}>
          History
        </NavLink>
        <button className="btn btn-outline" onClick={handleLogout}>
          Logout
        </button>
      </div>
    </nav>
  )
}
