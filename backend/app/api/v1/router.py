from fastapi import APIRouter
from app.api.v1 import projects, risk_scores, review_actions

api_router = APIRouter()
api_router.include_router(projects.router, prefix="/projects", tags=["projects"])
api_router.include_router(risk_scores.router, prefix="/risk_scores", tags=["risk_scores"])
api_router.include_router(review_actions.router, prefix="", tags=["reviews"])
