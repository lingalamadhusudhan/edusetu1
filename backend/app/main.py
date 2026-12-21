from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers.education import router
from app.routers.auth import router as auth_router
from app.routers.users import router as users_router
from app.routers.students import router as students_router
from app.routers.institutions import router as institution_router

app = FastAPI(title="EduSetu API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {"application": "EduSetu", "status": "ok"}


@app.get("/api/health")
def health():
    return {"status": "healthy"}


@app.get("/api/education-levels")
def education_levels():
    return {"levels": ["10th", "Intermediate", "Degree"]}


@app.get("/api/roles")
def roles():
    return {"roles": ["platform_admin", "institution_admin", "teacher", "parent", "student"]}

app.include_router(institution_router)
app.include_router(router)
app.include_router(auth_router)
app.include_router(users_router)
app.include_router(students_router, prefix="/api/v1/students", tags=["students"])
