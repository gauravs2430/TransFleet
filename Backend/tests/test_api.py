import pytest


@pytest.mark.asyncio
async def test_health_check(client):
    resp = await client.get("/")
    assert resp.status_code == 200
    assert "active" in resp.json()["message"].lower()


@pytest.mark.asyncio
async def test_register_login_and_me(client):
    reg = await client.post(
        "/api/auth/register",
        json={
            "email": "manager1@transitops.test",
            "password": "StrongPassword123!",
            "role": "manager",
            "name": "Alex Manager",
        },
    )
    assert reg.status_code == 201

    # Duplicate email rejected
    dup = await client.post(
        "/api/auth/register",
        json={
            "email": "manager1@transitops.test",
            "password": "StrongPassword123!",
            "role": "manager",
            "name": "Alex Manager",
        },
    )
    assert dup.status_code == 400

    # Wrong password rejected
    bad_login = await client.post(
        "/api/auth/login",
        data={"username": "manager1@transitops.test", "password": "WrongPassword"},
    )
    assert bad_login.status_code == 400

    # Valid login
    login = await client.post(
        "/api/auth/login",
        data={"username": "manager1@transitops.test", "password": "StrongPassword123!"},
    )
    assert login.status_code == 200
    token = login.json()["access_token"]

    # /me with token
    me = await client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["email"] == "manager1@transitops.test"
    assert "password" not in me.json()


@pytest.mark.asyncio
async def test_me_unauthenticated_returns_401(client):
    resp = await client.get("/api/auth/me")
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_vehicles_crud_and_duplicate_guard(client, make_auth_headers):
    mgr_headers = await make_auth_headers("manager", "veh_mgr@transitops.test")

    # Create
    create = await client.post(
        "/api/vehicles",
        json={
            "regNo": "MH-12-AB-1001",
            "name": "Volvo FH16",
            "type": "Heavy Truck",
            "capacity": 18000,
            "odometer": 42000,
            "cost": 95000,
            "status": "Available",
        },
        headers=mgr_headers,
    )
    assert create.status_code == 201
    veh_id = create.json()["id"]

    # Duplicate regNo blocked
    dup = await client.post(
        "/api/vehicles",
        json={
            "regNo": "MH-12-AB-1001",
            "name": "Volvo FH16 Dup",
            "type": "Heavy Truck",
            "capacity": 18000,
            "odometer": 42000,
            "cost": 95000,
        },
        headers=mgr_headers,
    )
    assert dup.status_code == 400

    # List
    lst = await client.get("/api/vehicles", headers=mgr_headers)
    assert lst.status_code == 200
    assert any(v["id"] == veh_id for v in lst.json())

    # Update
    upd = await client.put(
        f"/api/vehicles/{veh_id}",
        json={
            "regNo": "MH-12-AB-1001",
            "name": "Volvo FH16 Updated",
            "type": "Heavy Truck",
            "capacity": 20000,
            "odometer": 43500,
            "cost": 95000,
            "status": "Available",
        },
        headers=mgr_headers,
    )
    assert upd.status_code == 200

    # Delete
    dele = await client.delete(f"/api/vehicles/{veh_id}", headers=mgr_headers)
    assert dele.status_code == 200


@pytest.mark.asyncio
async def test_vehicles_rbac_blocks_driver_mutations(client, make_auth_headers):
    drv_headers = await make_auth_headers("driver", "veh_drv@transitops.test")

    # Driver can read vehicles
    get_resp = await client.get("/api/vehicles", headers=drv_headers)
    assert get_resp.status_code == 200

    # Driver cannot add vehicles
    post_resp = await client.post(
        "/api/vehicles",
        json={
            "regNo": "MH-12-NO-9999",
            "name": "Unauthorized Truck",
            "type": "Van",
            "capacity": 2000,
            "odometer": 1000,
            "cost": 25000,
        },
        headers=drv_headers,
    )
    assert post_resp.status_code == 403


@pytest.mark.asyncio
async def test_drivers_crud_and_rbac(client, make_auth_headers):
    safety_headers = await make_auth_headers("safety officer", "drv_safety@transitops.test")
    drv_headers = await make_auth_headers("driver", "drv_user@transitops.test")

    # Driver role blocked from /api/drivers
    blocked = await client.get("/api/drivers", headers=drv_headers)
    assert blocked.status_code == 403

    # Safety officer creates driver
    create = await client.post(
        "/api/drivers",
        json={
            "name": "Arjun Mehta",
            "licenseNo": "DL-MH-0092",
            "category": "Heavy",
            "expiryDate": "2028-12-31",
            "safetyScore": 94,
            "status": "Available",
        },
        headers=safety_headers,
    )
    assert create.status_code == 201
    drv_id = create.json()["id"]

    # Duplicate license blocked
    dup = await client.post(
        "/api/drivers",
        json={
            "name": "Arjun Duplicate",
            "licenseNo": "DL-MH-0092",
            "category": "Heavy",
            "expiryDate": "2028-12-31",
            "safetyScore": 90,
        },
        headers=safety_headers,
    )
    assert dup.status_code == 400

    # Update & Delete
    upd = await client.put(
        f"/api/drivers/{drv_id}",
        json={
            "name": "Arjun Mehta",
            "licenseNo": "DL-MH-0092",
            "category": "Heavy",
            "expiryDate": "2029-06-30",
            "safetyScore": 96,
            "status": "Available",
        },
        headers=safety_headers,
    )
    assert upd.status_code == 200

    dele = await client.delete(f"/api/drivers/{drv_id}", headers=safety_headers)
    assert dele.status_code == 200


@pytest.mark.asyncio
async def test_maintenance_auto_syncs_vehicle_to_in_shop(client, make_auth_headers):
    mgr_headers = await make_auth_headers("manager", "maint_mgr@transitops.test")
    fin_headers = await make_auth_headers("financial analyst", "maint_fin@transitops.test")

    # Financial analyst blocked from maintenance
    assert (await client.get("/api/maintenance", headers=fin_headers)).status_code == 403

    # Create vehicle first
    await client.post(
        "/api/vehicles",
        json={
            "regNo": "KA-01-MN-7777",
            "name": "Scania R500",
            "type": "Heavy Truck",
            "capacity": 22000,
            "odometer": 15000,
            "cost": 110000,
            "status": "Available",
        },
        headers=mgr_headers,
    )

    # Log maintenance -> should auto-set vehicle status to "In Shop"
    log_resp = await client.post(
        "/api/maintenance",
        json={
            "vehicleId": "KA-01-MN-7777",
            "serviceType": "Brake Inspection",
            "date": "2026-12-14",
            "cost": 450.0,
            "description": "Routine brake pad replacement",
            "status": "Pending",
        },
        headers=mgr_headers,
    )
    assert log_resp.status_code == 201
    log_id = log_resp.json()["id"]

    vehicles = (await client.get("/api/vehicles", headers=mgr_headers)).json()
    target = next(v for v in vehicles if v["regNo"] == "KA-01-MN-7777")
    assert target["status"] == "In Shop"

    # Cleanup
    assert (await client.delete(f"/api/maintenance/{log_id}", headers=mgr_headers)).status_code == 200


@pytest.mark.asyncio
async def test_expenses_crud_and_rbac(client, make_auth_headers):
    fin_headers = await make_auth_headers("financial analyst", "exp_fin@transitops.test")
    safety_headers = await make_auth_headers("safety officer", "exp_safety@transitops.test")

    # Safety officer blocked from expenses
    assert (await client.get("/api/expenses", headers=safety_headers)).status_code == 403

    # Financial analyst logs fuel expense
    create = await client.post(
        "/api/expenses",
        json={
            "vehicleId": "KA-01-MN-7777",
            "date": "2026-12-14",
            "type": "Fuel",
            "amount": 174.0,
            "desc": "Highway diesel refill",
            "liters": 120.0,
            "costPerLiter": 1.45,
        },
        headers=fin_headers,
    )
    assert create.status_code == 201
    exp_id = create.json()["id"]

    lst = await client.get("/api/expenses", headers=fin_headers)
    assert lst.status_code == 200
    assert any(e["id"] == exp_id for e in lst.json())

    upd = await client.put(
        f"/api/expenses/{exp_id}",
        json={
            "vehicleId": "KA-01-MN-7777",
            "date": "2026-12-14",
            "type": "Fuel",
            "amount": 180.0,
            "desc": "Updated refill",
            "liters": 120.0,
            "costPerLiter": 1.50,
        },
        headers=fin_headers,
    )
    assert upd.status_code == 200

    dele = await client.delete(f"/api/expenses/{exp_id}", headers=fin_headers)
    assert dele.status_code == 200


@pytest.mark.asyncio
async def test_trip_lifecycle_and_dashboard_reports_aggregation(client):
    # Create 4 trips and transition them across all lifecycle states
    t1 = (await client.post("/api/trips/", json={"source": "Mumbai", "dest": "Pune", "vehicleId": "v1", "driverId": "d1", "weight": 4500})).json()["trip_id"]
    t2 = (await client.post("/api/trips/", json={"source": "Delhi", "dest": "Jaipur", "vehicleId": "v2", "driverId": "d2", "weight": 6000})).json()["trip_id"]
    t3 = (await client.post("/api/trips/", json={"source": "Surat", "dest": "Vadodara", "vehicleId": "v3", "driverId": "d3", "weight": 3000})).json()["trip_id"]
    t4 = (await client.post("/api/trips/", json={"source": "Chennai", "dest": "Bengaluru", "vehicleId": "v4", "driverId": "d4", "weight": 5000})).json()["trip_id"]

    # t1 stays Draft
    # t2 -> Dispatched ("On Trip")
    assert (await client.post(f"/api/trips/{t2}/dispatch")).status_code == 200
    # t3 -> Dispatched -> Completed
    assert (await client.post(f"/api/trips/{t3}/dispatch")).status_code == 200
    assert (await client.post(f"/api/trips/{t3}/complete")).status_code == 200
    # t4 -> Cancelled
    assert (await client.post(f"/api/trips/{t4}/cancel")).status_code == 200

    # Verify single-trip fetch & invalid ID handling
    fetched = await client.get(f"/api/trips/{t3}")
    assert fetched.status_code == 200
    assert fetched.json()["status"] == "Completed"
    assert (await client.get("/api/trips/invalid-object-id")).status_code == 400

    # Verify $group aggregation in /api/dashboard/ and /api/reports/
    dash = (await client.get("/api/dashboard/")).json()
    assert dash == {
        "totalTrips": 4,
        "activeTrips": 1,
        "completedTrips": 1,
        "cancelledTrips": 1,
        "pendingTrips": 1,
    }

    rep = (await client.get("/api/reports/")).json()["summary"]
    assert rep == {
        "totalTrips": 4,
        "draftTrips": 1,
        "activeTrips": 1,
        "completedTrips": 1,
        "cancelledTrips": 1,
    }
