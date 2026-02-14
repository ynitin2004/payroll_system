"""
Payroll Processing Models
Models for Labour Code 2025 compliant payroll processing
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any, Literal
from datetime import datetime, date
from enum import Enum


class TaxRegime(str, Enum):
    """Tax regime options"""
    OLD = "old"
    NEW = "new"


class EmployeeSelection(BaseModel):
    """Employee selection criteria for payroll processing"""
    type: Literal["all", "department", "specific"] = Field(..., description="Type of employee selection")
    department_ids: Optional[List[str]] = Field(None, description="List of department IDs (for department type)")
    employee_ids: Optional[List[str]] = Field(None, description="List of employee IDs (for specific type)")


class PayrollProcessingRequest(BaseModel):
    """Request model for payroll processing"""
    payroll_cycle_id: str = Field(..., description="ID of the payroll cycle to process")
    country: Literal["India", "Indonesia"] = Field(default="India", description="Country for payroll processing")
    employee_selection: Optional[EmployeeSelection] = Field(None, description="Employee selection criteria")
    force_recalculate: Optional[bool] = Field(default=False, description="Force recalculation even if already processed")
    include_overtime: Optional[bool] = Field(default=True, description="Include overtime calculations")
    include_bonuses: Optional[bool] = Field(default=True, description="Include bonus calculations")
    include_allowances: Optional[bool] = Field(default=True, description="Include all allowances from compensation module")


class LabourCode2025CalculationRequest(BaseModel):
    """Request for Labour Code 2025 calculation testing"""
    gross_salary: int = Field(..., gt=0, description="Monthly gross salary")
    employment_type: str = Field(default="full-time", description="Type of employment")
    location: str = Field(default="Mumbai", description="Employee location")
    tax_regime: Literal["old", "new"] = Field(default="new", description="Tax regime")
    state: str = Field(default="Maharashtra", description="State for professional tax")


class PayrollRecordResponse(BaseModel):
    """Response model for individual payroll record"""
    employee_id: str
    employee_name: str
    basic_salary: int
    hra_amount: int
    special_allowance: int
    transport_allowance: int
    meal_allowance: int
    other_allowances: int
    commission: int
    performance_bonus: int
    wage_base: int
    gross_salary: int
    epf_employee: int
    epf_employer: int
    esi_employee: int
    esi_employer: int
    professional_tax: int
    gratuity: int
    income_tax: int
    total_earnings: int
    total_deductions: int
    net_pay: int
    total_ctc: int
    labour_code_compliant: bool
    compliance_warnings: Optional[List[str]] = None
    status: str


class PayrollProcessingResponse(BaseModel):
    """Response model for payroll processing"""
    success: bool
    message: str
    cycle_id: str
    processed_count: int
    total_gross_pay: int
    total_deductions: int
    total_net_pay: int
    total_ctc: int
    labour_code_2025_compliant: bool
    processing_time_seconds: float
    records: Optional[List[PayrollRecordResponse]] = None


class LabourCode2025Result(BaseModel):
    """Labour Code 2025 calculation result"""
    gross_salary: int
    basic: int
    hra: int
    special_allowance: int
    commission: int = 0
    performance_bonus: int = 0
    wage_base: int
    wage_base_percentage: float
    epf_employee: int
    epf_employer: int
    esi_employee: int
    esi_employer: int
    professional_tax: int
    gratuity: int
    total_earnings: int
    total_deductions: int
    net_pay: int
    total_ctc: int
    is_labour_code_compliant: bool
    compliance_warnings: List[str] = []


class LabourCode2025TestResponse(BaseModel):
    """Response for Labour Code 2025 calculation testing"""
    input: LabourCode2025CalculationRequest
    result: LabourCode2025Result
    calculation_time_ms: float


class PayrollCycleInfo(BaseModel):
    """Payroll cycle information"""
    id: str
    cycle_name: str
    pay_period_start: date
    pay_period_end: date
    status: str
    country: str
    total_employees: Optional[int] = None
    processed_count: Optional[int] = None
    total_gross_salary: Optional[int] = None
    total_net_salary: Optional[int] = None
    created_at: datetime
    processed_at: Optional[datetime] = None


class PayrollDashboardResponse(BaseModel):
    """Response for payroll dashboard data"""
    current_cycles: List[PayrollCycleInfo]
    total_employees: int
    pending_cycles: int
    completed_cycles: int
    total_monthly_salary: int
    labour_code_compliance_rate: float


# =============================================================================
# STATUTORY CALCULATION MODELS
# =============================================================================

class PFCalculationResult(BaseModel):
    """PF calculation result"""
    basic_salary: int
    pf_employee: int
    pf_employer: int
    pf_admin: int = 0
    eps_contribution: int = 0
    edli_contribution: int = 0
    total_pf: int
    pf_applicable: bool = True
    pf_ceiling_applied: bool = False


class ESICalculationResult(BaseModel):
    """ESI calculation result"""
    gross_salary: int
    esi_employee: int
    esi_employer: int
    total_esi: int
    esi_applicable: bool
    ceiling: int = 21000


class ProfessionalTaxResult(BaseModel):
    """Professional Tax calculation result"""
    gross_salary: int
    professional_tax: int
    state: str
    slab_applied: str = ""


class GratuityResult(BaseModel):
    """Gratuity calculation result"""
    basic_salary: int
    annual_gratuity_provision: int
    monthly_gratuity_provision: int
    gratuity_rate: float = 4.81


class TDSCalculationResult(BaseModel):
    """TDS calculation result"""
    annual_gross: int
    taxable_income: int
    tax_before_cess: int
    cess: int
    total_annual_tax: int
    monthly_tds: int
    tax_regime: str
    rebate_applied: int = 0
    effective_tax_rate: float


# =============================================================================
# PAYSLIP MODELS
# =============================================================================

class PayslipPreviewRequest(BaseModel):
    """Request for payslip preview"""
    employee_id: str
    cycle_id: Optional[str] = None


class PayslipGenerateRequest(BaseModel):
    """Request to generate payslip"""
    employee_id: str
    cycle_id: Optional[str] = None


class PayslipSendRequest(BaseModel):
    """Request to send payslip"""
    employee_id: str
    cycle_id: Optional[str] = None


class BulkPayslipRequest(BaseModel):
    """Request for bulk payslip operations"""
    cycle_id: Optional[str] = None
    department_id: Optional[str] = None
    country: str = "india"


# =============================================================================
# QUICK CALCULATION MODELS
# =============================================================================

class QuickCalculationRequest(BaseModel):
    """Request for quick statutory calculation (no employee needed)"""
    basic_salary: int = Field(..., gt=0, description="Monthly basic salary")
    gross_salary: int = Field(..., gt=0, description="Monthly gross salary")
    state: str = Field(default="MH", description="State code for Professional Tax")
    tax_regime: Literal["old", "new"] = Field(default="new", description="Tax regime")
    annual_gross: Optional[int] = Field(None, description="Annual gross (default: gross * 12)")
    deductions: Optional[Dict[str, int]] = Field(None, description="Tax deductions (80C, 80D, etc.)")


class TDSComparisonRequest(BaseModel):
    """Request for comparing TDS under old vs new regime"""
    annual_gross: int = Field(..., gt=0, description="Annual gross salary")
    section80C: int = Field(default=0, description="80C deductions (max 1.5L)")
    section80D: int = Field(default=0, description="80D deductions (health insurance)")
    section80CCD1B: int = Field(default=0, description="NPS contribution (max 50K)")
    hra_exemption: int = Field(default=0, description="HRA exemption amount")
    home_loan_interest: int = Field(default=0, description="Home loan interest (max 2L)")


class SingleEmployeePayrollRequest(BaseModel):
    """Request for single employee payroll calculation"""
    employee_id: str = Field(..., description="Employee UUID")
    month: int = Field(..., ge=1, le=12, description="Payroll month (1-12)")
    year: int = Field(..., ge=2020, le=2030, description="Payroll year")
    preview_mode: bool = Field(default=True, description="If true, don't save to database")


class DepartmentPayrollRequest(BaseModel):
    """Request for department-wise payroll processing"""
    department_id: str = Field(..., description="Department UUID or name")
    month: int = Field(..., ge=1, le=12, description="Payroll month (1-12)")
    year: int = Field(..., ge=2020, le=2030, description="Payroll year")
    preview_mode: bool = Field(default=True, description="If true, don't save to database")


class BulkPayrollRequest(BaseModel):
    """Request for bulk payroll processing (all employees)"""
    month: int = Field(..., ge=1, le=12, description="Payroll month (1-12)")
    year: int = Field(..., ge=2020, le=2030, description="Payroll year")
    preview_mode: bool = Field(default=True, description="If true, don't save to database")
    department_filter: Optional[str] = Field(None, description="Optional department filter")
