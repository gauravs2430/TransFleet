from fastapi import APIRouter
from database import db

router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"]
)


async def get_trip_status_counts() -> dict:
    """Aggregate trip counts by status in a single MongoDB $group round-trip."""
    counts = {"Draft": 0, "On Trip": 0, "Completed": 0, "Cancelled": 0}
    total = 0
    async for doc in db.trips.aggregate([{"$group": {"_id": "$status", "count": {"$sum": 1}}}]):
        status_key = doc.get("_id")
        count = doc.get("count", 0)
        total += count
        if status_key in counts:
            counts[status_key] = count
    return {
        "totalTrips": total,
        "activeTrips": counts["On Trip"],
        "completedTrips": counts["Completed"],
        "cancelledTrips": counts["Cancelled"],
        "pendingTrips": counts["Draft"],
    }


@router.get("/")
async def dashboard():
    return await get_trip_status_counts()