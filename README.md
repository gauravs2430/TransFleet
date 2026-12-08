# 🚛 TransFleet — Fleet & Logistics Management Platform

A full-stack fleet management platform designed to simplify vehicle operations, driver management, trip planning, maintenance tracking, and financial operations.

**Manage your fleet. Optimize operations. Stay in control.**

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?style=flat-square&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-18+-61DAFB?style=flat-square&logo=react&logoColor=black)
![MongoDB](https://img.shields.io/badge/MongoDB-Database-47A248?style=flat-square&logo=mongodb&logoColor=white)
![Vite](https://img.shields.io/badge/Vite-Build%20Tool-646CFF?style=flat-square&logo=vite&logoColor=white)

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [System Architecture](#️-system-architecture)
- [Technology Stack](#️-technology-stack)
- [Project Structure](#-project-structure)
- [Getting Started](#-getting-started)
- [Environment Configuration](#-environment-configuration)
- [API Reference](#-api-reference)
- [Role-Based Access Control](#-role-based-access-control)
- [Roadmap](#-roadmap)
- [Contributing](#-contributing)

---

## 🎯 Overview

TransFleet is a fleet and logistics management platform that provides a centralized environment for managing transportation operations.

The platform brings together essential fleet management workflows, allowing organizations to manage vehicles, onboard drivers, coordinate trips, monitor maintenance activities, and maintain operational expense records.

### The Problem

Managing transportation operations often involves disconnected systems and manual processes:

- Vehicle and driver information is scattered across multiple records.
- Trip assignments require manual coordination.
- Maintenance schedules are difficult to track.
- Fuel and operational expenses are maintained separately.
- Managers lack a centralized overview of fleet activities.

### The Approach

TransFleet provides a centralized management platform with dedicated modules for fleet operations, trip management, maintenance, and financial tracking.

---

## ✨ Features

### 🔐 Authentication & Access Management

- JWT-based authentication.
- Secure password hashing.
- Role-based access control.
- Protected frontend routes.
- Session persistence.

### 🚗 Vehicle Management

- Add, update, and remove vehicles.
- Maintain vehicle registration information.
- Track vehicle type and carrying capacity.
- Monitor odometer readings.
- Manage vehicle operational status.

### 👨‍✈️ Driver Management

- Maintain driver profiles.
- Store driving license information.
- Track driver availability.
- Monitor safety scores.
- Identify upcoming license expirations.

### 🗺️ Trip Management

- Create and manage trips.
- Assign vehicles and drivers.
- Validate cargo weight against vehicle capacity.
- Manage trip status transitions.
- Synchronize vehicle and driver availability.

### 🔧 Maintenance Management

- Record vehicle maintenance activities.
- Track maintenance costs.
- Maintain service descriptions and dates.
- Monitor pending and completed maintenance.
- Update vehicle availability based on maintenance status.

### 💰 Financial Management

- Record fuel consumption.
- Calculate fuel expenses.
- Maintain general operational expenses.
- Categorize transportation-related costs.

### 📊 Dashboard & Reporting

- Fleet overview and operational statistics.
- Trip status summaries.
- Centralized operational information.
- Database-driven reporting.

---

## 🏗️ System Architecture

TransFleet follows a client-server architecture.

```text
              TRANSFLEET PLATFORM
                      |
          +-----------+-----------+
          |                       |
     FRONTEND                 BACKEND
      React                   FastAPI
          |                       |
     API Client              REST APIs
          |                       |
          +-----------+-----------+
                      |
                  MongoDB
                      |
          +-----------+-----------+
          |           |           |
        Users      Vehicles      Trips
          |           |           |
        Drivers   Maintenance   Expenses
```

### Application Flow

1. Users access the TransFleet web application.
2. Authentication validates user credentials.
3. Users are directed to their respective dashboards.
4. Authorized users manage vehicles and drivers.
5. Fleet managers create trips and assign resources.
6. The backend validates operational constraints.
7. Trip status updates synchronize associated resources.
8. Maintenance and financial records are maintained.
9. Dashboard endpoints provide operational summaries.

---

## 🛠️ Technology Stack

| Category | Technology |
|---|---|
| Frontend | React.js |
| Build Tool | Vite |
| Routing | React Router |
| Backend | FastAPI |
| Programming Language | Python |
| Database | MongoDB |
| Database Driver | Motor |
| Authentication | JWT |
| Data Validation | Pydantic |
| Password Security | bcrypt |
| API Server | Uvicorn |
| Version Control | Git & GitHub |

---

## 📁 Project Structure

```text
TransFleet/
│
├── Frontend/
│   ├── src/
│   │   ├── api/
│   │   ├── app/
│   │   │   ├── components/
│   │   │   ├── context/
│   │   │   ├── pages/
│   │   │   └── router/
│   │   ├── components/
│   │   ├── App.jsx
│   │   └── index.css
│   ├── index.html
│   └── package.json
│
├── Backend/
│   ├── routers/
│   ├── app/
│   │   ├── routes/
│   │   └── schemas/
│   ├── models/
│   ├── main.py
│   ├── database.py
│   ├── security.py
│   ├── config.py
│   └── requirements.txt
│
└── README.md
```

---

## 🚀 Getting Started

### Prerequisites

Make sure you have installed:

- Node.js 18 or later
- npm
- Python 3.11 or later
- MongoDB Atlas account or local MongoDB installation
- Git

### Clone the Repository

```bash
git clone https://github.com/gauravs2430/TransFleet.git

cd TransFleet
```

### Backend Setup

Navigate to the backend directory:

```bash
cd Backend
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate the environment.

**macOS / Linux**

```bash
source venv/bin/activate
```

**Windows**

```bash
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure your environment variables and start the server:

```bash
python -m uvicorn main:app --reload --port 8000
```

Backend API:

`http://127.0.0.1:8000`

API documentation:

`http://127.0.0.1:8000/docs`

### Frontend Setup

Open another terminal:

```bash
cd Frontend
```

Install dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

Frontend:

`http://localhost:5173`

---

## 🔑 Environment Configuration

Create a `.env` file inside the `Backend/` directory.

```env
MONGODB_URI=your_mongodb_connection_string
DATABASE_NAME=transfleet

SECRET_KEY=your_secret_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440
```

**Important:** Never commit environment files, database credentials, or secret keys to GitHub.

---

## 📡 API Reference

The backend exposes RESTful endpoints for the different platform modules.

| Module | Method | Endpoint |
|---|---|---|
| Authentication | POST | `/api/auth/register` |
| Authentication | POST | `/api/auth/login` |
| Authentication | GET | `/api/auth/me` |
| Vehicles | GET | `/api/vehicles` |
| Vehicles | POST | `/api/vehicles` |
| Vehicles | PUT | `/api/vehicles/{id}` |
| Vehicles | DELETE | `/api/vehicles/{id}` |
| Drivers | GET | `/api/drivers` |
| Drivers | POST | `/api/drivers` |
| Trips | GET | `/api/trips` |
| Trips | POST | `/api/trips` |
| Maintenance | GET | `/api/maintenance` |
| Expenses | GET | `/api/expenses` |
| Dashboard | GET | `/api/dashboard` |
| Reports | GET | `/api/reports` |

For detailed request and response schemas, visit the FastAPI Swagger documentation at `/docs`.

---

## 👥 Role-Based Access Control

The application supports role-based access for different operational responsibilities.

| Role | Responsibilities |
|---|---|
| Fleet Manager | Fleet operations and resource management |
| Driver | Driver-related trip operations |
| Safety Officer | Driver safety and maintenance monitoring |
| Financial Analyst | Fuel and expense management |

Access to individual operations is controlled by backend authorization rules.

---

## 🔭 Roadmap

Potential areas for further development:

- [ ] Real-time GPS vehicle tracking.
- [ ] Interactive route visualization.
- [ ] AI-powered trip and route optimization.
- [ ] Predictive vehicle maintenance.
- [ ] Advanced fleet analytics.
- [ ] Automated maintenance notifications.
- [ ] PDF report generation.
- [ ] Mobile application for drivers.
- [ ] Multi-tenant fleet management.

---

## 🤝 Contributing

Contributions, suggestions, and feedback are welcome.

If you would like to contribute:

1. Fork the repository.
2. Create a feature branch.
3. Implement your changes.
4. Test your implementation.
5. Submit a pull request.

Follow conventional commit messages:

- `feat:` New functionality
- `fix:` Bug fixes
- `docs:` Documentation
- `refactor:` Code improvements
- `test:` Tests

---

## 📄 License & Attribution

Review the applicable license and original project terms before redistributing or modifying inherited code. Appropriate attribution for reused components must be retained.

---

<div align="center">

**TransFleet**

*Building smarter fleet management solutions.*

</div>
