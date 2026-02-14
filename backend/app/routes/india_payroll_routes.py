"""
India Payroll Routes
FastAPI routes for comprehensive Indian payroll processing
Supports: Single Employee, All Employees, Department-wise processing
"""

from fastapi import APIRouter, HTTPException, Depends, Query
from fastapi.responses import JSONResponse, StreamingResponse
from typing import List, Optional, Literal
from datetime import datetime
import logging
import io

from ..models.payroll_models import (
    SingleEmployeePayrollRequest,
    DepartmentPayrollRequest,
    BulkPayrollRequest,
    QuickCalculationRequest,
    TDSComparisonRequest,
    TaxRegime
)
from ..services.india_payroll_calculator import (
    IndiaPayrollCalculator, 
    TaxRegime as CalcTaxRegime,
    get_india_payroll_calculator
)
from ..database import get_supabase_client

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/india-payroll", tags=["india-payroll"])


# Dependency to get calculator instance
def get_calculator() -> IndiaPayrollCalculator:
    """Get calculator instance with database client"""
    return get_india_payroll_calculator(get_supabase_client())


# =========================================================================
# HEALTH CHECK
# =========================================================================

@router.get("/health")
async def health_check():
    """Health check for India Payroll service"""
    return {
        "status": "healthy",
        "service": "india_payroll_calculator",
        "version": "2.0",
        "features": [
            "single_employee_payroll",
            "department_wise_payroll",
            "bulk_payroll_processing",
            "pf_calculation",
            "esi_calculation",
            "professional_tax",
            "tds_old_new_regime",
            "gratuity_provision",
            "lop_deduction",
            "overtime_payment"
        ],
        "supported_states": ["MH", "KA", "TN", "WB", "DL", "GJ", "AP", "TG"],
        "timestamp": datetime.utcnow().isoformat()
    }


# =========================================================================
# SINGLE EMPLOYEE PAYROLL
# =========================================================================

@router.post("/calculate/single")
async def calculate_single_employee_payroll(
    request: SingleEmployeePayrollRequest,
    calculator: IndiaPayrollCalculator = Depends(get_calculator)
):
    """
    Calculate complete payroll for a single employee
    
    Returns detailed breakdown of:
    - Earnings (Basic, HRA, Allowances, OT)
    - Deductions (PF, ESI, PT, TDS, LOP)
    - Employer Contributions (PF, ESI, Gratuity)
    - Net Pay and CTC
    """
    try:
        result = await calculator.calculate_employee_payroll(
            employee_id=request.employee_id,
            month=request.month,
            year=request.year,
            preview_mode=request.preview_mode
        )
        
        return {
            "success": True,
            "message": "Payroll calculated successfully",
            "data": result
        }
        
    except Exception as e:
        logger.error(f"Single employee payroll error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Payroll calculation failed: {str(e)}")


@router.get("/calculate/employee/{employee_id}")
async def get_employee_payroll(
    employee_id: str,
    month: int = Query(..., ge=1, le=12),
    year: int = Query(..., ge=2020, le=2030),
    preview: bool = Query(default=True),
    calculator: IndiaPayrollCalculator = Depends(get_calculator)
):
    """GET endpoint for single employee payroll (convenience endpoint)"""
    try:
        result = await calculator.calculate_employee_payroll(
            employee_id=employee_id,
            month=month,
            year=year,
            preview_mode=preview
        )
        
        return {
            "success": True,
            "data": result
        }
        
    except Exception as e:
        logger.error(f"Employee payroll GET error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# =========================================================================
# DEPARTMENT-WISE PAYROLL
# =========================================================================

@router.post("/calculate/department")
async def calculate_department_payroll(
    request: DepartmentPayrollRequest,
    calculator: IndiaPayrollCalculator = Depends(get_calculator)
):
    """
    Process payroll for all employees in a department
    
    Returns:
    - Individual payroll for each employee
    - Department totals
    - Success/failure counts
    """
    try:
        result = await calculator.process_department_payroll(
            department_id=request.department_id,
            month=request.month,
            year=request.year,
            preview_mode=request.preview_mode
        )
        
        return {
            "success": True,
            "message": f"Department payroll processed: {result['processed_count']}/{result['total_employees']} employees",
            "data": result
        }
        
    except Exception as e:
        logger.error(f"Department payroll error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Department payroll failed: {str(e)}")


@router.get("/calculate/department/{department_id}")
async def get_department_payroll(
    department_id: str,
    month: int = Query(..., ge=1, le=12),
    year: int = Query(..., ge=2020, le=2030),
    preview: bool = Query(default=True),
    calculator: IndiaPayrollCalculator = Depends(get_calculator)
):
    """GET endpoint for department payroll"""
    try:
        result = await calculator.process_department_payroll(
            department_id=department_id,
            month=month,
            year=year,
            preview_mode=preview
        )
        
        return {
            "success": True,
            "data": result
        }
        
    except Exception as e:
        logger.error(f"Department payroll GET error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# =========================================================================
# BULK PAYROLL (ALL EMPLOYEES)
# =========================================================================

@router.post("/calculate/all")
async def calculate_all_employees_payroll(
    request: BulkPayrollRequest,
    calculator: IndiaPayrollCalculator = Depends(get_calculator)
):
    """
    Process payroll for ALL active employees
    
    Returns:
    - Individual payroll for each employee
    - Organization totals
    - Department-wise summary
    - Success/failure counts
    
    ⚠️ Use with caution - processes all employees
    """
    try:
        result = await calculator.process_all_employees_payroll(
            month=request.month,
            year=request.year,
            preview_mode=request.preview_mode
        )
        
        return {
            "success": True,
            "message": f"Bulk payroll processed: {result['processed_count']}/{result['total_employees']} employees",
            "data": result
        }
        
    except Exception as e:
        logger.error(f"Bulk payroll error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Bulk payroll failed: {str(e)}")


# =========================================================================
# QUICK STATUTORY CALCULATIONS (NO EMPLOYEE NEEDED)
# =========================================================================

@router.post("/calculate/quick")
async def quick_statutory_calculation(
    request: QuickCalculationRequest,
    calculator: IndiaPayrollCalculator = Depends(get_calculator)
):
    """
    Quick calculation for statutory components
    No employee needed - just provide salary details
    
    Useful for:
    - Salary simulation
    - Offer letter preparation
    - What-if analysis
    """
    try:
        # Calculate each component
        pf = await calculator.calculate_pf(request.basic_salary)
        esi = await calculator.calculate_esi(request.gross_salary)
        pt = await calculator.calculate_professional_tax(request.gross_salary, request.state)
        gratuity = await calculator.calculate_gratuity(request.basic_salary)
        
        annual_gross = request.annual_gross or (request.gross_salary * 12)
        tds = await calculator.calculate_tds(
            annual_gross,
            CalcTaxRegime(request.tax_regime),
            request.deductions or {}
        )
        
        # Calculate totals
        total_employee_deductions = pf['pf_employee'] + esi['esi_employee'] + pt['professional_tax'] + tds['monthly_tds']
        total_employer_contribution = pf['pf_employer'] + pf['pf_admin'] + esi['esi_employer'] + gratuity['monthly_gratuity_provision']
        net_pay = request.gross_salary - total_employee_deductions
        ctc = request.gross_salary + total_employer_contribution
        
        return {
            "success": True,
            "data": {
                "input": {
                    "basic_salary": request.basic_salary,
                    "gross_salary": request.gross_salary,
                    "state": request.state,
                    "tax_regime": request.tax_regime
                },
                "statutory": {
                    "pf": pf,
                    "esi": esi,
                    "professional_tax": pt,
                    "gratuity": gratuity,
                    "tds": tds
                },
                "summary": {
                    "gross_salary": request.gross_salary,
                    "total_employee_deductions": total_employee_deductions,
                    "total_employer_contribution": total_employer_contribution,
                    "net_pay": net_pay,
                    "ctc": ctc
                },
                "breakdown": {
                    "deductions": {
                        "pf_employee": pf['pf_employee'],
                        "esi_employee": esi['esi_employee'],
                        "professional_tax": pt['professional_tax'],
                        "tds": tds['monthly_tds'],
                        "total": total_employee_deductions
                    },
                    "employer": {
                        "pf_employer": pf['pf_employer'],
                        "pf_admin": pf['pf_admin'],
                        "esi_employer": esi['esi_employer'],
                        "gratuity": gratuity['monthly_gratuity_provision'],
                        "total": total_employer_contribution
                    }
                }
            }
        }
        
    except Exception as e:
        logger.error(f"Quick calculation error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# =========================================================================
# INDIVIDUAL STATUTORY CALCULATIONS
# =========================================================================

@router.get("/calculate/pf")
async def calculate_pf_only(
    basic_salary: int = Query(..., gt=0, description="Monthly basic salary"),
    calculator: IndiaPayrollCalculator = Depends(get_calculator)
):
    """Calculate PF for given basic salary"""
    try:
        result = await calculator.calculate_pf(basic_salary)
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/calculate/esi")
async def calculate_esi_only(
    gross_salary: int = Query(..., gt=0, description="Monthly gross salary"),
    calculator: IndiaPayrollCalculator = Depends(get_calculator)
):
    """Calculate ESI for given gross salary"""
    try:
        result = await calculator.calculate_esi(gross_salary)
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/calculate/professional-tax")
async def calculate_pt_only(
    gross_salary: int = Query(..., gt=0, description="Monthly gross salary"),
    state: str = Query(default="MH", description="State code"),
    calculator: IndiaPayrollCalculator = Depends(get_calculator)
):
    """Calculate Professional Tax for given salary and state"""
    try:
        result = await calculator.calculate_professional_tax(gross_salary, state)
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/calculate/gratuity")
async def calculate_gratuity_only(
    basic_salary: int = Query(..., gt=0, description="Monthly basic salary"),
    calculator: IndiaPayrollCalculator = Depends(get_calculator)
):
    """Calculate Gratuity provision for given basic salary"""
    try:
        result = await calculator.calculate_gratuity(basic_salary)
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/calculate/tds")
async def calculate_tds_only(
    annual_gross: int = Query(..., gt=0, description="Annual gross salary"),
    regime: Literal["old", "new"] = Query(default="new", description="Tax regime"),
    section80C: int = Query(default=0, description="80C deductions"),
    section80D: int = Query(default=0, description="80D deductions"),
    calculator: IndiaPayrollCalculator = Depends(get_calculator)
):
    """Calculate TDS for given annual gross and regime"""
    try:
        result = await calculator.calculate_tds(
            annual_gross,
            CalcTaxRegime(regime),
            {"section80C": section80C, "section80D": section80D}
        )
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# =========================================================================
# TDS COMPARISON (OLD VS NEW REGIME)
# =========================================================================

@router.post("/calculate/tds-comparison")
async def compare_tds_regimes(
    request: TDSComparisonRequest,
    calculator: IndiaPayrollCalculator = Depends(get_calculator)
):
    """
    Compare TDS under Old vs New tax regime
    
    Helps employees decide which regime is better for them
    """
    try:
        deductions = {
            "section80C": request.section80C,
            "section80D": request.section80D,
            "section80CCD1B": request.section80CCD1B,
            "hra_exemption": request.hra_exemption,
            "home_loan_interest": request.home_loan_interest
        }
        
        # Calculate for both regimes
        old_regime = await calculator.calculate_tds(request.annual_gross, CalcTaxRegime.OLD, deductions)
        new_regime = await calculator.calculate_tds(request.annual_gross, CalcTaxRegime.NEW, {})
        
        # Determine which is better
        savings = old_regime['total_annual_tax'] - new_regime['total_annual_tax']
        recommended = "new" if new_regime['total_annual_tax'] <= old_regime['total_annual_tax'] else "old"
        
        return {
            "success": True,
            "data": {
                "annual_gross": request.annual_gross,
                "deductions_claimed": deductions,
                "old_regime": old_regime,
                "new_regime": new_regime,
                "comparison": {
                    "old_annual_tax": old_regime['total_annual_tax'],
                    "new_annual_tax": new_regime['total_annual_tax'],
                    "old_monthly_tds": old_regime['monthly_tds'],
                    "new_monthly_tds": new_regime['monthly_tds'],
                    "savings_with_new": savings if savings > 0 else 0,
                    "savings_with_old": -savings if savings < 0 else 0,
                    "recommended_regime": recommended,
                    "monthly_difference": abs(old_regime['monthly_tds'] - new_regime['monthly_tds'])
                },
                "recommendation": f"Based on your deductions, the {recommended.upper()} regime saves you ₹{abs(savings):,} annually (₹{abs(savings)//12:,}/month)"
            }
        }
        
    except Exception as e:
        logger.error(f"TDS comparison error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# =========================================================================
# CONFIGURATION ENDPOINTS
# =========================================================================

@router.get("/config/statutory-rates")
async def get_statutory_rates(
    calculator: IndiaPayrollCalculator = Depends(get_calculator)
):
    """Get current statutory rates configuration"""
    try:
        config = await calculator._load_statutory_config()
        
        return {
            "success": True,
            "data": {
                "pf": {
                    "employee_rate": f"{config.pf_employee_rate * 100}%",
                    "employer_rate": f"{config.pf_employer_rate * 100}%",
                    "ceiling_amount": config.pf_ceiling,
                    "fixed_amount_if_above_ceiling": config.pf_fixed_amount,
                    "admin_rate": f"{config.pf_admin_rate * 100}%"
                },
                "esi": {
                    "employee_rate": f"{config.esi_employee_rate * 100}%",
                    "employer_rate": f"{config.esi_employer_rate * 100}%",
                    "ceiling_amount": config.esi_ceiling,
                    "rule": "Applicable only if Gross ≤ ₹21,000"
                },
                "gratuity": {
                    "rate": f"{config.gratuity_rate * 100}%",
                    "rule": "Payable after 5 years of service"
                }
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/config/professional-tax/{state}")
async def get_professional_tax_slabs(
    state: str,
    calculator: IndiaPayrollCalculator = Depends(get_calculator)
):
    """Get Professional Tax slabs for a state"""
    try:
        slabs = await calculator._load_pt_config(state)
        
        return {
            "success": True,
            "data": {
                "state": state,
                "slabs": [
                    {
                        "min_salary": s.min_salary,
                        "max_salary": s.max_salary or "No limit",
                        "monthly_tax": s.monthly_tax
                    }
                    for s in slabs
                ]
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/config/tax-slabs/{regime}")
async def get_tax_slabs(
    regime: Literal["old", "new"],
    calculator: IndiaPayrollCalculator = Depends(get_calculator)
):
    """Get Income Tax slabs for a regime"""
    try:
        slabs = await calculator._load_tax_slabs(CalcTaxRegime(regime))
        
        return {
            "success": True,
            "data": {
                "regime": regime,
                "financial_year": "FY 2024-25",
                "slabs": [
                    {
                        "min_income": s.min_income,
                        "max_income": s.max_income or "No limit",
                        "rate": f"{s.rate}%"
                    }
                    for s in slabs
                ],
                "additional_info": {
                    "standard_deduction": 50000,
                    "cess": "4% Health & Education Cess on tax",
                    "rebate_87a": "Up to ₹7L (new) / ₹5L (old) - full tax rebate"
                }
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# =========================================================================
# PDF PAYSLIP & EXPORT ENDPOINTS
# =========================================================================

@router.post("/export/payslip/{employee_id}")
async def generate_payslip_pdf(
    employee_id: str,
    month: int = Query(..., ge=1, le=12),
    year: int = Query(..., ge=2020, le=2030),
    calculator: IndiaPayrollCalculator = Depends(get_calculator)
):
    """Generate PDF payslip for a single employee"""
    try:
        from ..services.payroll_exports import payslip_generator
        
        # First calculate payroll
        result = await calculator.calculate_employee_payroll(employee_id, month, year)
        
        if not result.get('success'):
            raise HTTPException(status_code=400, detail=result.get('error', 'Calculation failed'))
        
        # Generate PDF
        pdf_content = await payslip_generator.generate_payslip(result)
        
        # Return as downloadable file
        emp_name = result.get('employee', {}).get('name', 'employee').replace(' ', '_')
        filename = f"payslip_{emp_name}_{month}_{year}.pdf"
        
        return StreamingResponse(
            io.BytesIO(pdf_content),
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename={filename}"
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Payslip generation error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/export/bank-file")
async def generate_bank_file(
    month: int = Query(..., ge=1, le=12),
    year: int = Query(..., ge=2020, le=2030),
    format: Literal["neft", "hdfc", "generic"] = Query(default="generic"),
    department_id: Optional[str] = Query(default=None),
    calculator: IndiaPayrollCalculator = Depends(get_calculator)
):
    """Generate bank payment file for bulk salary transfer"""
    try:
        from ..services.payroll_exports import bank_exporter
        
        # Calculate payroll for all or department
        if department_id:
            result = await calculator.process_department_payroll(department_id, month, year)
        else:
            result = await calculator.process_all_employees_payroll(month, year)
        
        if not result.get('success'):
            raise HTTPException(status_code=400, detail=result.get('error', 'Calculation failed'))
        
        payroll_results = result.get('results', [])
        
        # Generate appropriate format
        if format == "neft":
            content = await bank_exporter.export_neft_file(payroll_results)
            filename = f"neft_salary_{month}_{year}.csv"
        elif format == "hdfc":
            content = await bank_exporter.export_hdfc_file(payroll_results)
            filename = f"hdfc_salary_{month}_{year}.csv"
        else:
            content = await bank_exporter.export_generic_csv(payroll_results)
            filename = f"salary_payment_{month}_{year}.csv"
        
        return StreamingResponse(
            io.BytesIO(content),
            media_type="text/csv",
            headers={
                "Content-Disposition": f"attachment; filename={filename}"
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Bank file export error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/export/summary-report")
async def generate_summary_report(
    month: int = Query(..., ge=1, le=12),
    year: int = Query(..., ge=2020, le=2030),
    department_id: Optional[str] = Query(default=None),
    calculator: IndiaPayrollCalculator = Depends(get_calculator)
):
    """Generate payroll summary report"""
    try:
        from ..services.payroll_exports import bank_exporter
        
        # Calculate payroll
        if department_id:
            result = await calculator.process_department_payroll(department_id, month, year)
        else:
            result = await calculator.process_all_employees_payroll(month, year)
        
        if not result.get('success'):
            raise HTTPException(status_code=400, detail=result.get('error', 'Calculation failed'))
        
        payroll_results = result.get('results', [])
        
        # Generate summary
        content = await bank_exporter.export_summary_report(payroll_results)
        filename = f"payroll_summary_{month}_{year}.csv"
        
        return StreamingResponse(
            io.BytesIO(content),
            media_type="text/csv",
            headers={
                "Content-Disposition": f"attachment; filename={filename}"
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Summary report error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# =========================================================================
# STATUTORY COMPLIANCE EXPORTS
# =========================================================================

@router.post("/export/pf-ecr")
async def generate_pf_ecr(
    month: int = Query(..., ge=1, le=12),
    year: int = Query(..., ge=2020, le=2030),
    establishment_id: str = Query(default="", description="EPFO Establishment ID"),
    calculator: IndiaPayrollCalculator = Depends(get_calculator)
):
    """Generate PF ECR (Electronic Challan cum Return) file"""
    try:
        from ..services.payroll_exports import statutory_exporter
        
        result = await calculator.process_all_employees_payroll(month, year)
        
        if not result.get('success'):
            raise HTTPException(status_code=400, detail=result.get('error', 'Calculation failed'))
        
        payroll_results = result.get('results', [])
        
        content = await statutory_exporter.export_pf_ecr(payroll_results, establishment_id)
        filename = f"pf_ecr_{month}_{year}.txt"
        
        return StreamingResponse(
            io.BytesIO(content),
            media_type="text/plain",
            headers={
                "Content-Disposition": f"attachment; filename={filename}"
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"PF ECR export error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/export/esi-return")
async def generate_esi_return(
    month: int = Query(..., ge=1, le=12),
    year: int = Query(..., ge=2020, le=2030),
    employer_code: str = Query(default="", description="ESI Employer Code"),
    calculator: IndiaPayrollCalculator = Depends(get_calculator)
):
    """Generate ESI monthly contribution return file"""
    try:
        from ..services.payroll_exports import statutory_exporter
        
        result = await calculator.process_all_employees_payroll(month, year)
        
        if not result.get('success'):
            raise HTTPException(status_code=400, detail=result.get('error', 'Calculation failed'))
        
        payroll_results = result.get('results', [])
        
        content = await statutory_exporter.export_esi_return(payroll_results, employer_code)
        filename = f"esi_return_{month}_{year}.csv"
        
        return StreamingResponse(
            io.BytesIO(content),
            media_type="text/csv",
            headers={
                "Content-Disposition": f"attachment; filename={filename}"
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"ESI return export error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/export/pt-return")
async def generate_pt_return(
    month: int = Query(..., ge=1, le=12),
    year: int = Query(..., ge=2020, le=2030),
    state: str = Query(default="Maharashtra", description="State for PT filing"),
    calculator: IndiaPayrollCalculator = Depends(get_calculator)
):
    """Generate Professional Tax return file"""
    try:
        from ..services.payroll_exports import statutory_exporter
        
        result = await calculator.process_all_employees_payroll(month, year)
        
        if not result.get('success'):
            raise HTTPException(status_code=400, detail=result.get('error', 'Calculation failed'))
        
        payroll_results = result.get('results', [])
        
        content = await statutory_exporter.export_pt_return(payroll_results, state)
        filename = f"pt_return_{state.lower()}_{month}_{year}.csv"
        
        return StreamingResponse(
            io.BytesIO(content),
            media_type="text/csv",
            headers={
                "Content-Disposition": f"attachment; filename={filename}"
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"PT return export error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
