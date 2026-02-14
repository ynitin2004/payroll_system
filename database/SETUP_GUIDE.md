# Supabase Database Setup Guide

## Step-by-Step Instructions

### Step 1: Open Supabase Dashboard
1. Go to [https://supabase.com/dashboard](https://supabase.com/dashboard)
2. Click on your project (**HR360** or **Hr360xlsmartv2**)

---

### Step 2: Open SQL Editor
1. In the left sidebar, click on **SQL Editor** (the icon looks like `<>`)
2. Click **+ New Query**

---

### Step 3: Run the Schema Script
1. Open the file `supabase_schema.sql` from this folder
2. Copy the entire content
3. Paste it into the SQL Editor
4. Click **Run** (or press Ctrl+Enter)

⚠️ **Note**: If you get any errors about existing tables, you may need to drop them first or run in a fresh project.

---

### Step 4: Enable Authentication
1. Go to **Authentication** in the left sidebar
2. Click **Providers**
3. Enable the providers you need:
   - ✅ Email (enabled by default)
   - ✅ Google (optional)
   - ✅ Microsoft (optional for corporate SSO)

---

### Step 5: Set Up User Roles
After a user signs up, you need to assign them a role. Run this in SQL Editor:

```sql
-- Example: Make a user an admin
INSERT INTO user_roles (user_id, role) 
VALUES ('USER_UUID_HERE', 'SUPER_ADMIN');
```

Available roles:
- `SUPER_ADMIN` - Full access
- `HR_ADMIN` - Manage employees
- `PAYROLL_MANAGER` - Run payroll
- `FINANCE` - View reports
- `EMPLOYEE` - View own data only

---

### Step 6: Get API Keys
1. Go to **Settings** → **API**
2. Copy:
   - **Project URL** (e.g., `https://xxx.supabase.co`)
   - **anon public** key (for frontend)
   - **service_role** key (for backend - keep secret!)

---

### Step 7: Connect from FastAPI

Create a `.env` file in your FastAPI project:

```env
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-anon-key
SUPABASE_SERVICE_KEY=your-service-role-key
```

Install the Supabase Python client:
```bash
pip install supabase
```

---

## Database Tables Overview

| Table | Purpose |
|-------|---------|
| `employees` | Employee master data |
| `salary_structures` | Monthly salary breakdown |
| `tax_declarations` | 80C, 80D, HRA declarations |
| `pay_periods` | Monthly pay cycles |
| `payroll_runs` | Each payroll batch |
| `payslips` | Individual payslips |
| `attendance` | Monthly attendance |
| `tax_slabs` | Income tax slabs |
| `professional_tax_slabs` | State-wise PT |
| `user_roles` | Authorization |
| `audit_logs` | Change tracking |

---

## Row Level Security (RLS)

RLS is enabled on sensitive tables. This means:
- **Admins** can see all data
- **Employees** can only see their own records
- The API automatically filters data based on the logged-in user

---

## Useful SQL Commands

### Create a Pay Period
```sql
INSERT INTO pay_periods (period_name, period_year, period_month, start_date, end_date, total_days, working_days)
VALUES ('January 2025', 2025, 1, '2025-01-01', '2025-01-31', 31, 23);
```

### Add an Employee
```sql
INSERT INTO employees (
    employee_id, name, father_name, joining_date, 
    pan_no, mobile_no, email_official,
    package_yearly, package_monthly
) VALUES (
    'EMP001', 'John Doe', 'Richard Doe', '2024-01-15',
    'ABCDE1234F', '9876543210', 'john@company.com',
    1200000, 100000
);
```

### Set Salary Structure
```sql
INSERT INTO salary_structures (
    employee_id, effective_from, 
    basic, hra, special_allowance,
    epf_employee, esi_employee,
    pf_company, pension_company, esi_company, gratuity, ctc
) VALUES (
    'EMPLOYEE_UUID', '2024-01-01',
    40000, 20000, 25000,
    4800, 0,
    3600, 1200, 0, 4000, 108000
);
```

---

## Next Steps

1. ✅ Run the schema SQL in Supabase
2. ✅ Set up authentication
3. ✅ Connect your FastAPI backend
4. ✅ Import employee data
5. ✅ Configure salary structures
6. ✅ Run your first payroll!
