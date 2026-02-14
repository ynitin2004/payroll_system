# 🧾 Simplify Payroll

<div align="center">

![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)
![Python](https://img.shields.io/badge/Python-3.11+-green.svg)
![React](https://img.shields.io/badge/React-19.0-61DAFB.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-009688.svg)
![License](https://img.shields.io/badge/license-MIT-yellow.svg)

**A modern, full-stack Indian Payroll Management System with Labour Code 2025 compliance**

[Features](#-features) • [Tech Stack](#-tech-stack) • [Installation](#-installation) • [API Docs](#-api-documentation) • [Contributing](#-contributing)

</div>

---

## 📋 Overview

Simplify Payroll is a comprehensive payroll processing system designed specifically for Indian businesses. It handles all statutory compliance requirements including PF, ESI, Professional Tax, and TDS calculations with support for both old and new tax regimes.

## ✨ Features

### 💰 Payroll Processing
- **Single Employee Calculation** - Calculate salary with complete statutory breakdown
- **Bulk Processing** - Upload Excel files to process 100-500+ employees at once
- **Department-wise Processing** - Process payroll by department

### 📊 Statutory Compliance (Labour Code 2025)
- **PF (Provident Fund)** - 12% Employee + 12% Employer (ceiling ₹15,000)
- **ESI (Employee State Insurance)** - 0.75% Employee + 3.25% Employer (ceiling ₹21,000)
- **Professional Tax** - State-wise slabs (MH, KA, TN, WB, DL, GJ, AP, TG)
- **TDS/Income Tax** - Old & New regime with Section 87A rebate
- **Gratuity** - 4.81% monthly provision

### 📄 Reports & Exports
- **PDF Payslips** - Professional payslips with company letterhead
- **Bank Files** - NEFT, HDFC, Generic CSV formats
- **Statutory Reports** - PF ECR, ESI Return, PT Return, Form 16

### 🔐 Security & Production Features
- **Rate Limiting** - API protection against abuse
- **Security Headers** - CSP, HSTS, X-Frame-Options
- **Request Tracking** - Distributed tracing with X-Request-ID
- **Structured Logging** - JSON logs for CloudWatch/ELK

## 🛠 Tech Stack

### Frontend
| Technology | Version | Purpose |
|------------|---------|---------|
| React | 19.x | UI Framework |
| TypeScript | 5.x | Type Safety |
| Vite | 7.x | Build Tool |
| Tailwind CSS | 4.x | Styling |
| React Router | 7.x | Routing |
| Axios | - | HTTP Client |
| Recharts | - | Data Visualization |

### Backend
| Technology | Version | Purpose |
|------------|---------|---------|
| Python | 3.11+ | Runtime |
| FastAPI | 0.109+ | Web Framework |
| Pydantic | 2.x | Data Validation |
| Supabase | - | Database & Auth |
| ReportLab | - | PDF Generation |
| OpenPyXL | - | Excel Processing |

### Database
| Technology | Purpose |
|------------|---------|
| PostgreSQL | Primary Database (via Supabase) |
| Supabase Auth | Authentication & JWT |

## 📁 Project Structure

```
simplify_payroll/
├── backend/
│   ├── main.py                 # FastAPI application entry
│   ├── requirements.txt        # Python dependencies
│   ├── .env.example           # Environment template
│   └── app/
│       ├── config.py          # Centralized configuration
│       ├── database.py        # Supabase client
│       ├── logging_config.py  # Structured logging
│       ├── middleware/        # Security, rate limiting, timing
│       ├── models/            # Pydantic models
│       ├── routes/            # API endpoints
│       └── services/          # Business logic
│           ├── india_payroll_calculator.py
│           ├── excel_processor.py
│           ├── payroll_exports.py
│           └── email_service.py
│
├── frontend/
│   ├── src/
│   │   ├── components/        # Reusable UI components
│   │   ├── contexts/          # React Context (Auth, Sidebar)
│   │   ├── pages/             # Route pages
│   │   └── lib/               # Utilities & API client
│   ├── package.json
│   └── vite.config.ts
│
├── database/
│   ├── supabase_schema.sql    # Database schema
│   ├── sample_data_import.sql # Test data
│   └── SETUP_GUIDE.md         # Database setup guide
│
└── supabase/
    └── migrations/            # Database migrations
```

## 🚀 Installation

### Prerequisites
- Python 3.11+
- Node.js 18+
- Supabase account (free tier works)

### 1️⃣ Clone the Repository
```bash
git clone https://github.com/ynitin2004/payroll_system.git
cd payroll_system
```

### 2️⃣ Backend Setup
```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
.\venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your Supabase credentials
```

### 3️⃣ Frontend Setup
```bash
cd frontend

# Install dependencies
npm install

# Configure environment
cp .env.example .env.local
# Edit .env.local with your configuration
```

### 4️⃣ Database Setup
1. Create a Supabase project at [supabase.com](https://supabase.com)
2. Run the schema from `database/supabase_schema.sql`
3. (Optional) Import sample data from `database/sample_data_import.sql`

### 5️⃣ Run the Application

**Backend:**
```bash
cd backend
uvicorn main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
npm run dev
```

Access the application:
- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## ⚙️ Environment Variables

### Backend (.env)
```env
# General
ENVIRONMENT=development
LOG_LEVEL=INFO

# Supabase
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_ANON_KEY=your-anon-key
SUPABASE_SERVICE_KEY=your-service-key

# Security
ENABLE_RATE_LIMITING=true
RATE_LIMIT_REQUESTS=100

# Email (optional)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
```

### Frontend (.env.local)
```env
VITE_SUPABASE_URL=https://your-project.supabase.co
VITE_SUPABASE_ANON_KEY=your-anon-key
VITE_API_URL=http://localhost:8000
```

## 📚 API Documentation

### Key Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| GET | `/readiness` | Kubernetes readiness probe |
| POST | `/api/india-payroll/calculate/single` | Calculate single employee payroll |
| POST | `/api/india-payroll/calculate/bulk` | Process multiple employees |
| POST | `/api/bulk-payroll/upload` | Upload Excel for bulk processing |
| GET | `/api/bulk-payroll/template` | Download Excel template |

### Interactive Documentation
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🧪 Testing

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test
```

## 🔒 Security Features

- ✅ **Rate Limiting** - Prevents API abuse (100 req/min default)
- ✅ **Security Headers** - CSP, X-Frame-Options, HSTS
- ✅ **Request Tracking** - X-Request-ID for distributed tracing
- ✅ **JWT Authentication** - Supabase Auth integration
- ✅ **Input Validation** - Pydantic models for all inputs
- ✅ **CORS Protection** - Configurable allowed origins

## 📈 Roadmap

- [ ] Multi-tenancy support
- [ ] Background job processing (Celery/Kafka)
- [ ] Advanced analytics dashboard
- [ ] Mobile app (React Native)
- [ ] Audit trail logging
- [ ] RBAC (Role-Based Access Control)

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👨‍💻 Author

**Nitin Yadav**
- GitHub: [@ynitin2004](https://github.com/ynitin2004)

---

<div align="center">

⭐ **Star this repo if you find it helpful!** ⭐

Made with ❤️ in India

</div>
