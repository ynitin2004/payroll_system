"""
Supabase Database Connection Module
"""
import os
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_KEY")  # Use service key for backend

if not SUPABASE_URL or not SUPABASE_KEY:
    raise ValueError("Missing Supabase credentials in environment variables")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)


def get_supabase_client() -> Client:
    """Get Supabase client instance"""
    return supabase


# ============================================================
# EMPLOYEE OPERATIONS
# ============================================================

async def get_all_employees(active_only: bool = True):
    """Fetch all employees"""
    query = supabase.table("employees").select("*")
    if active_only:
        query = query.eq("is_active", True)
    response = query.execute()
    return response.data


async def get_employee_by_id(employee_id: str):
    """Fetch employee by employee_id"""
    response = supabase.table("employees")\
        .select("*")\
        .eq("employee_id", employee_id)\
        .single()\
        .execute()
    return response.data


async def create_employee(employee_data: dict):
    """Create a new employee"""
    response = supabase.table("employees")\
        .insert(employee_data)\
        .execute()
    return response.data


async def update_employee(employee_uuid: str, employee_data: dict):
    """Update an employee"""
    response = supabase.table("employees")\
        .update(employee_data)\
        .eq("id", employee_uuid)\
        .execute()
    return response.data


# ============================================================
# SALARY STRUCTURE OPERATIONS
# ============================================================

async def get_salary_structure(employee_uuid: str):
    """Get current salary structure for an employee"""
    response = supabase.table("salary_structures")\
        .select("*")\
        .eq("employee_id", employee_uuid)\
        .eq("is_current", True)\
        .single()\
        .execute()
    return response.data


async def create_salary_structure(salary_data: dict):
    """Create salary structure for an employee"""
    # First, mark all existing structures as not current
    supabase.table("salary_structures")\
        .update({"is_current": False})\
        .eq("employee_id", salary_data["employee_id"])\
        .execute()
    
    # Insert new salary structure
    salary_data["is_current"] = True
    response = supabase.table("salary_structures")\
        .insert(salary_data)\
        .execute()
    return response.data


# ============================================================
# PAYROLL OPERATIONS
# ============================================================

async def get_pay_period(year: int, month: int):
    """Get pay period for a specific month"""
    response = supabase.table("pay_periods")\
        .select("*")\
        .eq("period_year", year)\
        .eq("period_month", month)\
        .single()\
        .execute()
    return response.data


async def create_pay_period(period_data: dict):
    """Create a new pay period"""
    response = supabase.table("pay_periods")\
        .insert(period_data)\
        .execute()
    return response.data


async def create_payroll_run(payroll_data: dict):
    """Create a new payroll run"""
    response = supabase.table("payroll_runs")\
        .insert(payroll_data)\
        .execute()
    return response.data


async def create_payslip(payslip_data: dict):
    """Create a payslip"""
    response = supabase.table("payslips")\
        .insert(payslip_data)\
        .execute()
    return response.data


async def get_payslips_for_run(payroll_run_id: str):
    """Get all payslips for a payroll run"""
    response = supabase.table("payslips")\
        .select("*, employees(*)")\
        .eq("payroll_run_id", payroll_run_id)\
        .execute()
    return response.data


async def get_employee_payslips(employee_uuid: str):
    """Get all payslips for an employee"""
    response = supabase.table("payslips")\
        .select("*, pay_periods(*)")\
        .eq("employee_id", employee_uuid)\
        .order("created_at", desc=True)\
        .execute()
    return response.data


# ============================================================
# TAX DECLARATION OPERATIONS
# ============================================================

async def get_tax_declaration(employee_uuid: str, financial_year: str):
    """Get tax declaration for an employee"""
    response = supabase.table("tax_declarations")\
        .select("*")\
        .eq("employee_id", employee_uuid)\
        .eq("financial_year", financial_year)\
        .single()\
        .execute()
    return response.data


async def upsert_tax_declaration(tax_data: dict):
    """Create or update tax declaration"""
    response = supabase.table("tax_declarations")\
        .upsert(tax_data, on_conflict="employee_id,financial_year")\
        .execute()
    return response.data


# ============================================================
# ATTENDANCE OPERATIONS
# ============================================================

async def get_attendance(employee_uuid: str, pay_period_id: str):
    """Get attendance for an employee in a pay period"""
    response = supabase.table("attendance")\
        .select("*")\
        .eq("employee_id", employee_uuid)\
        .eq("pay_period_id", pay_period_id)\
        .single()\
        .execute()
    return response.data


async def upsert_attendance(attendance_data: dict):
    """Create or update attendance"""
    response = supabase.table("attendance")\
        .upsert(attendance_data, on_conflict="employee_id,pay_period_id")\
        .execute()
    return response.data


# ============================================================
# TAX SLAB OPERATIONS
# ============================================================

async def get_tax_slabs(tax_regime: str, financial_year: str = "2024-25"):
    """Get tax slabs for a regime"""
    response = supabase.table("tax_slabs")\
        .select("*")\
        .eq("tax_regime", tax_regime)\
        .eq("financial_year", financial_year)\
        .eq("is_active", True)\
        .order("min_income")\
        .execute()
    return response.data


async def get_professional_tax(state: str, gross_salary: float):
    """Get professional tax for a state based on salary"""
    response = supabase.table("professional_tax_slabs")\
        .select("*")\
        .eq("state", state)\
        .lte("min_salary", gross_salary)\
        .eq("is_active", True)\
        .order("min_salary", desc=True)\
        .limit(1)\
        .execute()
    
    if response.data:
        return response.data[0]["pt_amount"]
    return 0


# ============================================================
# REPORTING VIEWS
# ============================================================

async def get_employee_payroll_summary():
    """Get employee payroll summary view"""
    response = supabase.table("v_employee_payroll_summary")\
        .select("*")\
        .execute()
    return response.data


async def get_monthly_payroll_summary(year: int = None, month: int = None):
    """Get monthly payroll summary view"""
    query = supabase.table("v_monthly_payroll_summary").select("*")
    if year:
        query = query.eq("period_year", year)
    if month:
        query = query.eq("period_month", month)
    response = query.execute()
    return response.data
