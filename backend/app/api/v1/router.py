from fastapi import APIRouter
from app.api.v1 import (
    admin,
    analytics,
    appointments,
    auth,
    camps,
    chatbot,
    consents,
    dpdp,
    emergency,
    facilities,
    knowledge,
    measurements,
    notifications,
    patients,
    records,
    reports,
    schemes,
    voice,
)

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth.router)
api_router.include_router(patients.router)
api_router.include_router(records.router)
api_router.include_router(consents.router)
api_router.include_router(dpdp.router)
api_router.include_router(chatbot.router)
api_router.include_router(knowledge.router)
api_router.include_router(reports.router)
api_router.include_router(measurements.router)
api_router.include_router(analytics.router)
api_router.include_router(facilities.router)
api_router.include_router(camps.router)
api_router.include_router(schemes.router)
api_router.include_router(emergency.router)
api_router.include_router(appointments.router)
api_router.include_router(notifications.router)
api_router.include_router(voice.router)
api_router.include_router(admin.router)
