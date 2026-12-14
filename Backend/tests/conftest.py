import os
import sys
import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport

# Ensure Backend/ is on sys.path
BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

import database
import security
from routers import auth, vehicles, drivers, maintenance, expenses
from app.routes import trips, dashboard, reports
from main import app

TEST_DB_NAME = "odoo_hackathon_test"


@pytest_asyncio.fixture(scope="session", autouse=True)
async def setup_test_db():
    """Bind all modules to an isolated test database and clean up after the suite."""
    test_db = database.client.get_database(TEST_DB_NAME)

    for mod in (database, security, auth, vehicles, drivers, maintenance, expenses, trips, dashboard):
        if hasattr(mod, "db"):
            mod.db = test_db

    # Ensure clean slate before tests
    for col in ("users", "vehicles", "drivers", "trips", "maintenance", "expenses"):
        await test_db[col].delete_many({})

    await test_db.users.create_index("email", unique=True)
    await test_db.vehicles.create_index("regNo", unique=True)
    await test_db.drivers.create_index("licenseNo", unique=True)
    await test_db.trips.create_index("status")
    await test_db.maintenance.create_index("vehicleId")

    yield test_db

    await database.client.drop_database(TEST_DB_NAME)


@pytest_asyncio.fixture
async def client():
    """Async HTTP client bound to the FastAPI ASGI app."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as ac:
        yield ac


@pytest_asyncio.fixture
async def make_auth_headers(client):
    """Register and log in a user with the requested role, returning Bearer headers."""
    created_emails = set()

    async def _make(role: str, email: str):
        if email not in created_emails:
            await client.post(
                "/api/auth/register",
                json={
                    "email": email,
                    "password": "TestPassword123!",
                    "role": role,
                    "name": f"Test {role}",
                },
            )
            created_emails.add(email)

        login_resp = await client.post(
            "/api/auth/login",
            data={"username": email, "password": "TestPassword123!"},
        )
        token = login_resp.json()["access_token"]
        return {"Authorization": f"Bearer {token}"}

    return _make
