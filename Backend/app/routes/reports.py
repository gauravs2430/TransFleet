from fastapi import APIRouter
from app.routes.dashboard import get_trip_status_counts

router = APIRouter(
    prefix="/reports",
    tags=["Reports"]
)


@router.get("/")
async def reports():
    counts = await get_trip_status_counts()
    return {
        "summary": {
            "totalTrips": counts["totalTrips"],
            "draftTrips": counts["pendingTrips"],
            "activeTrips": counts["activeTrips"],
            "completedTrips": counts["completedTrips"],
            "cancelledTrips": counts["cancelledTrips"],
        }
    }