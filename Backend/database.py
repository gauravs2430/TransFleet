import os
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import ASCENDING
from dotenv import load_dotenv

load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
client = AsyncIOMotorClient(
    MONGODB_URI,
    maxPoolSize=50,
    minPoolSize=5,
    serverSelectionTimeoutMS=5000,
)
db = client.get_database("odoo_hackathon")


async def init_db():
    """Verify MongoDB connectivity and ensure query/uniqueness indexes exist."""
    await client.admin.command("ping")
    await db.users.create_index([("email", ASCENDING)], unique=True)
    await db.vehicles.create_index([("regNo", ASCENDING)], unique=True)
    await db.drivers.create_index([("licenseNo", ASCENDING)], unique=True)
    await db.trips.create_index([("status", ASCENDING)])
    await db.maintenance.create_index([("vehicleId", ASCENDING)])