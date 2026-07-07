# AI Powered Debt Relief & Financial Recovery Platform

An AI-powered web application that helps borrowers manage debt, analyze
financial health, and generate lender-specific settlement negotiation
strategies — built with **React.js**, **FastAPI**, **SQLite + SQLAlchemy**,
and **Google Gemini AI**.

This matches the 5-layer enterprise architecture:
`User Layer → Frontend (React+Vite) → API (FastAPI) → AI & Financial
Processing → Database (SQLite/SQLAlchemy)`

---

## Features (mapped to project scenarios)

| Scenario | Feature | Where |
|---|---|---|
| 1 | AI-powered settlement recommendation + debt stress analysis | `Settlement Predictor` page, `/api/settlement/predict` |
| 2 | Gemini-powered negotiation letter/email generator (with automatic rule-based fallback if no API key) | `AI Negotiation` page, `/api/negotiation/generate` |
| 3 | Financial health dashboard, EMI ratio, negotiation history | `Dashboard` & `History` pages |

Also included: JWT authentication, full loan CRUD, and a responsive UI.

---

## Project structure

```
debt-relief-platform/
├── backend/                  FastAPI + SQLAlchemy + SQLite + Gemini
│   ├── app/
│   │   ├── main.py            App entrypoint, CORS, routers
│   │   ├── database.py        SQLAlchemy engine/session
│   │   ├── models.py          User, Loan, Settlement, NegotiationHistory
│   │   ├── schemas.py         Pydantic request/response models
│   │   ├── dependencies.py    JWT "current user" dependency
│   │   ├── core/
│   │   │   ├── config.py      Env-driven settings
│   │   │   └── security.py    Password hashing + JWT helpers
│   │   ├── services/
│   │   │   ├── financial_engine.py   Financial health / debt stress / settlement logic
│   │   │   └── gemini_service.py     Gemini AI + rule-based fallback letter generator
│   │   └── routers/
│   │       ├── auth.py
│   │       ├── loans.py
│   │       ├── financial.py
│   │       ├── settlement.py
│   │       └── negotiation.py
│   ├── requirements.txt
│   └── .env.example
└── frontend/                 React 18 + Vite + React Router + Axios
    ├── src/
    │   ├── pages/             Login, Register, Dashboard, Loans,
    │   │                      SettlementPredictor, NegotiationGenerator, History
    │   ├── components/        Navbar, ProtectedRoute
    │   ├── context/           AuthContext (JWT session state)
    │   ├── api/                Axios client + endpoint functions
    │   └── index.css
    ├── package.json
    └── .env.example
```

---

## 1. Backend setup

**Requirements:** Python 3.9+ (3.11 recommended)

```bash
cd backend
python -m venv venv

# Activate the virtual environment
source venv/bin/activate        # macOS/Linux
venv\Scripts\activate           # Windows

pip install -r requirements.txt
```

Configure environment variables:

```bash
cp .env.example .env
```

Then edit `.env`:
- `SECRET_KEY` — set any long random string (used to sign JWTs)
- `GEMINI_API_KEY` — optional. Get a free key at
  https://aistudio.google.com/app/apikey. **If left blank, the app still
  works fully** — negotiation letters are generated using a built-in
  rule-based template instead of Gemini.

Run the API server:

```bash
uvicorn app.main:app --reload --port 8000
```

- API base URL: http://127.0.0.1:8000
- Interactive Swagger docs: http://127.0.0.1:8000/docs
- SQLite database file `debt_relief.db` is created automatically on first run.

---

## 2. Frontend setup

**Requirements:** Node.js 18+

```bash
cd frontend
npm install
cp .env.example .env
```

Confirm `.env` points at your backend:
```
VITE_API_BASE_URL=http://127.0.0.1:8000
```

Run the dev server:

```bash
npm run dev
```

Open http://localhost:5173 — register an account, add a loan, and try the
Settlement Predictor and AI Negotiation Letter Generator.

For a production build:
```bash
npm run build       # outputs static files to frontend/dist
npm run preview      # preview the production build locally
```

---

## 3. Using the platform

1. **Register** with your name, email, password, and monthly income.
2. Go to **Loans** → add a loan (lender name, outstanding amount, EMI,
   overdue months, interest rate).
3. Check your **Dashboard** for financial health score, debt stress level,
   EMI-to-income ratio, and personalized guidance.
4. Go to **Settlement Predictor**, pick a loan, and generate an AI-driven
   settlement recommendation.
5. Go to **AI Negotiation**, pick a loan and tone (professional / assertive
   / empathetic), and generate a ready-to-send negotiation letter.
6. View all past AI-generated letters under **History**.

---

## How the "AI" works

- **Financial Health Engine** (`services/financial_engine.py`): a
  transparent, rule-based scoring model computing EMI-to-income ratio,
  monthly surplus, a weighted debt-stress score, and a settlement-percentage
  estimate based on overdue duration and stress level. This is deterministic
  by design so results are explainable and always available.
- **Gemini AI Negotiation Generator** (`services/gemini_service.py`): sends
  the borrower's financial profile to Google's `gemini-1.5-flash` model to
  draft a tailored negotiation strategy and letter. If `GEMINI_API_KEY` is
  not set, or the Gemini call fails for any reason (quota, network, invalid
  key), the app **automatically falls back** to a professionally-worded
  rule-based template — the feature never hard-fails for the user. The UI
  shows a badge indicating whether a letter was "Generated by Gemini AI" or
  "Rule-based (fallback)".

---

## Security notes for production deployment

- Change `SECRET_KEY` to a strong random value and never commit `.env` files.
- Swap SQLite for PostgreSQL/MySQL for multi-user production use (only the
  `DATABASE_URL` in `.env` needs to change; SQLAlchemy handles the rest).
- Put the FastAPI app behind HTTPS (e.g. via Nginx or a managed platform).
- Restrict CORS (`FRONTEND_ORIGIN`) to your actual deployed frontend domain.
- Consider rate-limiting `/api/negotiation/generate` if exposing the Gemini
  key to public traffic, since each call consumes API quota.
