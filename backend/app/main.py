
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="EduSetu API",
    description="Integrated Education Management System",
    version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["GET"],
    allow_headers=["*"]
)


@app.get("/")
def home():
    return {
        "application": "EduSetu",
        "message": "Welcome to EduSetu",
        "version": "0.1.0",
        "status": "running"
    }


@app.get("/api/health")
def health():
    return {
        "status": "healthy",
        "service": "edusetu-backend"
    }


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
