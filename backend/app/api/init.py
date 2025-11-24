from fastapi import APIRouter
from .endpoints import auth, teachers, students, classes, exams, templates, grading, reports, health

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(teachers.router, prefix="/teachers", tags=["teachers"])
api_router.include_router(students.router, prefix="/students", tags=["students"])
api_router.include_router(classes.router, prefix="/classes", tags=["classes"])
api_router.include_router(exams.router, prefix="/exams", tags=["exams"])
api_router.include_router(templates.router, prefix="/templates", tags=["templates"])
api_router.include_router(grading.router, prefix="/grading", tags=["grading"])
api_router.include_router(reports.router, prefix="/reports", tags=["reports"])
api_router.include_router(health.router, prefix="/health", tags=["health"])