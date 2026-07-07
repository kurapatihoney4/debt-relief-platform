from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.core.config import settings
from app.routers import auth, loans, financial, settlement, negotiation

# Create all tables on startup (fine for SQLite / dev; use Alembic migrations
# for a production Postgres deployment).
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI Powered Debt Relief & Financial Recovery Platform",
    description=(
        "API for managing loans, analyzing financial health, generating "
        "AI-powered settlement recommendations, and negotiation letters."
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_ORIGIN, "http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(loans.router)
app.include_router(financial.router)
app.include_router(settlement.router)
app.include_router(negotiation.router)


@app.get("/", tags=["Root"])
def root():
    return {
        "message": "AI Powered Debt Relief & Financial Recovery Platform API",
        "docs": "/docs",
        "status": "running",
    }


@app.get("/api/health", tags=["Root"])
def health_check():
    return {"status": "ok"}
