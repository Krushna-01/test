# LeaveFlow — Employee Leave Management System

A complete, production-ready corporate leave management system built with **FastAPI** + **React** + **PostgreSQL**.

---

## Features

| Module | Details |
|---|---|
| Authentication | JWT-based login for Admin, HR, Manager, Employee |
| Employee Management | Full CRUD with profile, department, manager assignment |
| Leave Types | 12 configurable leave categories (Vacation, Sick, Casual, PTO, Maternity, Paternity, etc.) |
| Leave Applications | Apply, approve/reject (2-level), cancel, document upload |
| Leave Balance | Auto-tracked per employee per year |
| Holiday Calendar | National, State, Company, Optional holidays |
| Leave Policy | Per-type rules: carry-forward, probation, sandwich rule |
| Dashboards | Role-specific dashboards with charts |
| Reports | Leave summary, balance report, monthly stats — Excel export |
| Notifications | In-app notification center with unread badges |
| Audit Log | All actions tracked |
| Dark Mode | Full dark/light theme |

---

## Tech Stack

### Backend
- **FastAPI** — REST API framework
- **SQLAlchemy 2.0** — ORM with PostgreSQL
- **Passlib + PyJWT** — Authentication & security
- **openpyxl** — Excel export
- **Pydantic v2** — Data validation

### Frontend
- **React 18** + **Vite** — Build tooling
- **Tailwind CSS** — Styling
- **TanStack React Query** — Data fetching & caching
- **React Router v6** — Client-side routing
- **Recharts** — Charts & analytics
- **React Hook Form** — Form management
- **Lucide React** — Icons

---

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- PostgreSQL 14+

### 1. Database Setup
```sql
CREATE DATABASE leaveflow;
```

### 2. Backend Setup
```bash
cd leaveflow/backend

# Copy environment file
cp .env.example .env
# Edit .env with your DATABASE_URL and SECRET_KEY

# Create virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Start the server
uvicorn app.main:app --reload --port 8001
```

**On first startup**, the server auto-creates all tables and seeds:
- 4 demo users (admin / hr / manager / employee)
- 6 departments
- 12 leave types
- Current year holidays

### 3. Frontend Setup
```bash
cd leaveflow/frontend

# Install dependencies
npm install

# Start dev server
npm run dev
```

Open: `http://localhost:5174`

---

## Demo Accounts

| Role | Email | Password |
|---|---|---|
| **Admin** | admin@leaveflow.com | Admin@123 |
| **HR** | hr@leaveflow.com | HR@123456 |
| **Manager** | manager@leaveflow.com | Manager@123 |
| **Employee** | employee@leaveflow.com | Emp@123456 |

---

## Environment Variables

```env
# Required
DATABASE_URL=postgresql://postgres:password@localhost:5432/leaveflow
SECRET_KEY=your_64_char_secret_key_here

# Optional (defaults work for dev)
APP_NAME=LeaveFlow
DEBUG=False
ACCESS_TOKEN_EXPIRE_MINUTES=480
CORS_ORIGINS=http://localhost:5174,http://localhost:3000
UPLOAD_DIR=uploads

# Email notifications (optional)
MAIL_USERNAME=your@email.com
MAIL_PASSWORD=app_password
MAIL_FROM=noreply@company.com
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
```

Generate a secret key:
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

---

## API Documentation

Once running, visit:
- **Swagger UI**: `http://localhost:8001/docs`
- **ReDoc**: `http://localhost:8001/redoc`

### Key Endpoints

```
POST   /api/auth/login               — Login
GET    /api/auth/me                  — Current user

GET    /api/employees/               — List employees
POST   /api/employees/               — Create employee
PUT    /api/employees/{id}           — Update employee

GET    /api/leave-types/             — List leave types
POST   /api/leave-types/             — Create leave type

GET    /api/leave-applications/      — List applications
POST   /api/leave-applications/      — Apply leave
POST   /api/leave-applications/{id}/approve — Approve/Reject

GET    /api/dashboard/admin          — Admin dashboard data
GET    /api/dashboard/employee       — Employee dashboard data
GET    /api/dashboard/manager        — Manager dashboard data

GET    /api/reports/leave-summary    — Leave summary report
GET    /api/reports/export/excel     — Export Excel report

GET    /api/notifications/           — List notifications
POST   /api/notifications/read-all   — Mark all as read

GET    /api/holidays/                — List holidays
POST   /api/holidays/                — Create holiday
```

---

## Project Structure

```
leaveflow/
├── backend/
│   ├── app/
│   │   ├── api/routes/        ← All REST endpoints
│   │   ├── core/              ← Config, DB, Security
│   │   ├── models/            ← SQLAlchemy models
│   │   ├── schemas/           ← Pydantic schemas
│   │   ├── services/          ← Business logic
│   │   └── main.py            ← FastAPI app + lifespan
│   ├── requirements.txt
│   └── .env.example
└── frontend/
    ├── src/
    │   ├── components/
    │   │   ├── layout/        ← AppShell, Sidebar, Header
    │   │   └── ui/            ← Reusable UI components
    │   ├── contexts/          ← AuthContext
    │   ├── hooks/             ← useTheme
    │   ├── lib/               ← api.js, utils.js
    │   ├── pages/
    │   │   ├── admin/         ← Admin pages
    │   │   ├── employee/      ← Employee pages
    │   │   ├── manager/       ← Manager pages
    │   │   └── hr/            ← HR pages
    │   ├── App.jsx            ← Router
    │   └── main.jsx           ← Entry point
    ├── package.json
    ├── tailwind.config.js
    └── vite.config.js
```

---

## Production Deployment

### Backend (Gunicorn + Nginx)
```bash
pip install gunicorn
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8001
```

### Frontend (Vite build)
```bash
npm run build
# Serve dist/ with Nginx or any static file server
```

### Nginx Config Example
```nginx
server {
    listen 80;
    server_name yourdomain.com;

    location /api {
        proxy_pass http://localhost:8001;
        proxy_set_header Host $host;
    }

    location / {
        root /path/to/leaveflow/frontend/dist;
        try_files $uri /index.html;
    }
}
```

### Docker Compose
```yaml
version: '3.8'
services:
  db:
    image: postgres:16
    environment:
      POSTGRES_DB: leaveflow
      POSTGRES_PASSWORD: password
    volumes: [pgdata:/var/lib/postgresql/data]
  
  backend:
    build: ./backend
    ports: ["8001:8001"]
    environment:
      DATABASE_URL: postgresql://postgres:password@db:5432/leaveflow
      SECRET_KEY: your_secret_key
    depends_on: [db]
  
  frontend:
    build: ./frontend
    ports: ["5174:80"]
    depends_on: [backend]

volumes:
  pgdata:
```

---

## Database Schema

| Table | Purpose |
|---|---|
| `users` | Authentication accounts + roles |
| `employees` | Employee master records |
| `departments` | Organization departments |
| `leave_types` | Configurable leave categories |
| `leave_applications` | Leave requests with 2-level approval |
| `leave_balances` | Per-employee per-year leave balances |
| `holidays` | Holiday calendar |
| `leave_policies` | Policy configuration per leave type |
| `notifications` | In-app notification queue |
| `audit_logs` | Action audit trail |

---

## Security

- Passwords hashed with **bcrypt**
- JWT tokens with configurable expiry
- Role-based access control on all endpoints
- CORS properly configured
- Input validation via Pydantic
- SQL injection prevention via SQLAlchemy ORM
