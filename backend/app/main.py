
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy import text
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.config import settings
from app.database import get_db
from app.routers.education import router


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "Integrated Education Management System "
        "for School, Intermediate and Degree"
    )
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=[
        "GET", "POST", "PUT", "DELETE"
    ],
    allow_headers=["*"]
)


app.include_router(router)


@app.get("/")
def home():
    return {
        "application": "EduSetu",
        "message": "Welcome to EduSetu",
        "version": settings.app_version,
        "status": "running"
    }


@app.get("/api/health")
def health():
    return {
        "status": "healthy",
        "service": "edusetu-backend"
    }


@app.get("/api/health/database")
def database_health(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))

        return {
            "status": "healthy",
            "database": "connected"
        }

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )


@app.get("/api/education-levels")
def education_levels():
    return {
        "levels": [
            "School",
            "Intermediate",
            "Degree"
        ]
    }


@app.get("/api/roles")
def roles():
    return {
        "roles": [
            "platform_admin",
            "government_officer",
            "institution_admin",
            "teacher",
            "parent",
            "student"
        ]
    }
