from fastapi import APIRouter

from app.routers import analysis, auth, briefing, oauth, slack, suggestions

api_router = APIRouter(prefix="/api")

api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(oauth.router, prefix="/oauth", tags=["oauth"])
api_router.include_router(slack.router, prefix="/slack", tags=["slack"])
api_router.include_router(suggestions.router, prefix="/suggestions", tags=["suggestions"])
api_router.include_router(analysis.router, prefix="/analysis", tags=["analysis"])
api_router.include_router(briefing.router, prefix="/briefing", tags=["briefing"])
