"""Aggregated API v1 router."""

from fastapi import APIRouter

from app.api.v1 import (
    admin,
    assessments,
    auth,
    careers,
    dashboard,
    dsa,
    mentor,
    opportunities,
    placements,
    planner,
    profiles,
    projects,
    resources,
    roadmaps,
    skills,
)

api_router = APIRouter()

# Phase 2: Auth, Profiles, Catalog, Diagnostic Assessments
api_router.include_router(auth.router)
api_router.include_router(profiles.router)
api_router.include_router(careers.router)
api_router.include_router(assessments.router)

# Phase 3: Skill-Gap Analysis, 8-Semester Roadmap, Weekly Planner, Dashboard
api_router.include_router(skills.router)
api_router.include_router(roadmaps.router)
api_router.include_router(planner.router)
api_router.include_router(dashboard.router)

# Phase 4: Resources, Projects, DSA Tracker, Opportunities, Placements
api_router.include_router(resources.router)
api_router.include_router(projects.router)
api_router.include_router(dsa.router)
api_router.include_router(opportunities.router)
api_router.include_router(placements.router)

# Phase 5 & 6: AI Mentor & Admin Console
api_router.include_router(mentor.router)
api_router.include_router(admin.router)
