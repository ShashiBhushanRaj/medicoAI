from fastapi import FastAPI
from app.api.routes import rag
from app.api.routes import agent

from app.database.database import engine, Base
from app.database import models
from fastapi.middleware.cors import CORSMiddleware


from app.api.routes import users
from app.api.routes import prescriptions
from app.api.routes import medications
from app.api.routes import reminders
from app.pharmacy import models as pharmacy_models
from app.api.routes import pharmacy

from app.api.routes import reports
from app.api.routes import auth

Base.metadata.create_all(
    bind=engine
)

Base.metadata.create_all(
    bind=engine
)

app = FastAPI(
    title="MedicoAI",
    description="AI-powered medication management system",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,

    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],

    allow_credentials=True,

    allow_methods=["*"],

    allow_headers=["*"],
)

app.include_router(
    auth.router
)

app.include_router(
    reports.router
)

app.include_router(
    pharmacy.router
)

app.include_router(
    reminders.router
)

app.include_router(
    agent.router
)


app.include_router(
    rag.router
)

app.include_router(
    users.router
)

app.include_router(
    prescriptions.router
)

app.include_router(
    medications.router
)


@app.get("/")
def root():

    return {
        "message": "Medical AI Agent API is running"
    }


@app.get("/health")
def health():

    return {
        "status": "healthy"
    }
    
