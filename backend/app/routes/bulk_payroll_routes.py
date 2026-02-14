"""
Bulk Payroll Routes - Excel Upload and Email Payslips
"""

import os
import logging
from typing import Optional
from datetime import datetime
from fastapi import APIRouter, HTTPException, UploadFile, File, Form, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from enum import Enum
import io

from ..services.excel_processor import (
    get_excel_processor, 
    ProcessingOption,
    SalaryBreakdown
)
from ..services.email_service import get_email_service

logger = logging.getLogger(__name__)


# Create router
router = APIRouter(
    prefix="/api/bulk-payroll",
    tags=["Bulk Payroll - Excel Upload"]
)


# =============================================================================
# REQUEST/RESPONSE MODELS
# =============================================================================

class ProcessingMode(str, Enum):
    """Processing mode options"""
    BASIC_ONLY = "basic_only"  # Only HRA, Basic, Special Allowance
    FULL_STATUTORY = "full_statutory"  # Include EPF, ESI, PT, TDS


class BulkPayrollResponse(BaseModel):
    """Response for bulk payroll processing"""
    success: bool
    message: str
    processed_count: int
    failed_count: int
    emails_sent: int
    emails_failed: int
    summary: dict
    details: Optional[list] = None


class PreviewResponse(BaseModel):
    """Response for payroll preview (before sending emails)"""
    success: bool
    message: str
    employee_count: int
    validation_errors: list
    preview_data: list
    summary: dict


# =============================================================================
# ROUTES
# =============================================================================

@router.get("/health")
async def health_check():
    """Health check for bulk payroll service"""
    email_service = get_email_service()
    
    return {
        "status": "healthy",
        "service": "bulk_payroll",
        "email_configured": email_service.is_configured(),
        "features": [
            "excel_upload",
            "payroll_processing",
            "email_payslips",
            "pdf_generation"
        ],
        "salary_breakdown": {
            "basic_percent": SalaryBreakdown.BASIC_PERCENT,
            "hra_percent": SalaryBreakdown.HRA_PERCENT,
            "special_allowance_percent": SalaryBreakdown.SPECIAL_ALLOWANCE_PERCENT
        }
    }


@router.get("/template")
async def download_template():
    """Download sample Excel template for payroll upload"""
    try:
        processor = get_excel_processor()
        excel_bytes = processor.generate_sample_excel()
        
        return StreamingResponse(
            io.BytesIO(excel_bytes),
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={
                "Content-Disposition": "attachment; filename=payroll_template.xlsx"
            }
        )
    except ImportError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        logger.error(f"Error generating template: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate template")


@router.post("/preview")
async def preview_payroll(
    file: UploadFile = File(..., description="Excel file with employee data"),
    processing_mode: ProcessingMode = Form(default=ProcessingMode.FULL_STATUTORY, description="Processing mode"),
    month: Optional[str] = Form(default=None, description="Month for payroll (e.g., 'January 2026')")
):
    """
    Preview payroll calculations before processing
    
    Upload an Excel file to see payroll calculations without sending emails.
    
    **Excel file should contain columns:**
    - Monthly Salary (required)
    - Working Days / Attendance (required)  
    - Email (required)
    - Name (optional)
    - Employee Code (optional)
    - Total Working Days (optional, default: 26)
    - State (optional, default: MH)
    
    **Processing Modes:**
    - `basic_only`: Only calculate HRA, Basic, Special Allowance
    - `full_statutory`: Include EPF, ESI, Professional Tax, TDS
    """
    try:
        # Read file content
        content = await file.read()
        
        if not content:
            raise HTTPException(status_code=400, detail="Empty file uploaded")
        
        # Validate file type
        if not file.filename.endswith(('.xlsx', '.xls')):
            raise HTTPException(
                status_code=400, 
                detail="Invalid file type. Please upload an Excel file (.xlsx or .xls)"
            )
        
        # Parse Excel
        processor = get_excel_processor()
        employees, errors = processor.parse_excel_file(content)
        
        if not employees and errors:
            return {
                "success": False,
                "message": "Failed to parse Excel file",
                "employee_count": 0,
                "validation_errors": errors,
                "preview_data": [],
                "summary": {}
            }
        
        # Convert processing mode
        proc_option = (
            ProcessingOption.BASIC_ONLY 
            if processing_mode == ProcessingMode.BASIC_ONLY 
            else ProcessingOption.FULL_STATUTORY
        )
        
        # Process payroll
        result = processor.process_bulk_payroll(
            employees=employees,
            processing_option=proc_option
        )
        
        # Format preview data
        preview_data = []
        for item in result['results']:
            payroll = item['payroll_data']
            preview_data.append({
                "employee_code": payroll['employee_code'],
                "name": payroll['name'],
                "email": payroll['email'],
                "monthly_salary": payroll['gross_salary'],
                "basic_salary": payroll['basic_salary'],
                "hra": payroll['hra'],
                "special_allowance": payroll['special_allowance'],
                "days_worked": payroll['days_worked'],
                "lop_days": payroll['lop_days'],
                "lop_deduction": payroll['lop_deduction'],
                "pf_employee": payroll['pf_employee'],
                "esi_employee": payroll['esi_employee'],
                "professional_tax": payroll['professional_tax'],
                "tds": payroll['tds'],
                "total_deductions": payroll['total_deductions'],
                "net_salary": payroll['net_salary']
            })
        
        return {
            "success": True,
            "message": f"Preview generated for {len(preview_data)} employees",
            "employee_count": len(preview_data),
            "validation_errors": errors + result.get('errors', []),
            "preview_data": preview_data,
            "summary": {
                **result['summary'],
                "processing_mode": processing_mode.value,
                "month": month or datetime.now().strftime('%B %Y')
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in preview: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/process", response_model=BulkPayrollResponse)
async def process_and_send_payslips(
    file: UploadFile = File(..., description="Excel file with employee data"),
    processing_mode: ProcessingMode = Form(default=ProcessingMode.FULL_STATUTORY),
    send_emails: bool = Form(default=True, description="Whether to send email payslips"),
    month: Optional[str] = Form(default=None, description="Month for payroll")
):
    """
    Process payroll from Excel and send payslips via email
    
    **Steps:**
    1. Upload Excel file with employee data
    2. System calculates salary breakdown (Basic 41%, HRA 20.5%, Special 38.5%)
    3. Applies statutory deductions if full_statutory mode selected
    4. Sends payslip emails to all employees
    
    **Required Excel columns:**
    - Monthly Salary
    - Working Days (attendance)
    - Email
    
    **Optional columns:**
    - Name
    - Employee Code
    - Total Working Days (default: 26)
    - State (for PT calculation, default: MH)
    """
    try:
        # Read file
        content = await file.read()
        
        if not content:
            raise HTTPException(status_code=400, detail="Empty file uploaded")
        
        if not file.filename.endswith(('.xlsx', '.xls')):
            raise HTTPException(
                status_code=400,
                detail="Invalid file type. Please upload an Excel file (.xlsx or .xls)"
            )
        
        # Parse Excel
        processor = get_excel_processor()
        employees, parse_errors = processor.parse_excel_file(content)
        
        if not employees:
            raise HTTPException(
                status_code=400,
                detail=f"No valid employee data found. Errors: {parse_errors}"
            )
        
        # Convert processing mode
        proc_option = (
            ProcessingOption.BASIC_ONLY
            if processing_mode == ProcessingMode.BASIC_ONLY
            else ProcessingOption.FULL_STATUTORY
        )
        
        # Process payroll
        result = processor.process_bulk_payroll(
            employees=employees,
            processing_option=proc_option
        )
        
        # Set month in payroll data
        month_year = month or datetime.now().strftime('%B %Y')
        for item in result['results']:
            item['payroll_data']['month_year'] = month_year
        
        # Send emails if requested
        emails_sent = 0
        emails_failed = 0
        email_details = []
        
        if send_emails:
            email_service = get_email_service()
            
            if not email_service.is_configured():
                logger.warning("Email service not configured. Skipping email sending.")
                email_details.append({
                    "warning": "Email service not configured. Set SMTP_USER and SMTP_PASSWORD in .env"
                })
            else:
                email_result = await email_service.send_bulk_payslips(result['results'])
                emails_sent = email_result['sent']
                emails_failed = email_result['failed']
                email_details = email_result['details']
        
        return BulkPayrollResponse(
            success=True,
            message=f"Processed {result['processed_count']} employees. Emails sent: {emails_sent}",
            processed_count=result['processed_count'],
            failed_count=result['failed_count'],
            emails_sent=emails_sent,
            emails_failed=emails_failed,
            summary={
                **result['summary'],
                "month": month_year,
                "parse_errors": parse_errors,
                "processing_errors": result.get('errors', [])
            },
            details=email_details if send_emails else None
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing payroll: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/calculate-single")
async def calculate_single_salary(
    monthly_salary: float = Form(..., description="Monthly gross salary"),
    working_days: int = Form(default=26, description="Days worked"),
    total_working_days: int = Form(default=26, description="Total working days in month"),
    state: str = Form(default="MH", description="State code for PT"),
    processing_mode: ProcessingMode = Form(default=ProcessingMode.FULL_STATUTORY)
):
    """
    Calculate payroll for a single salary (quick calculation)
    
    Useful for testing or single employee calculations.
    
    **Salary Breakdown:**
    - Basic: 41% of gross
    - HRA: 20.5% of gross  
    - Special Allowance: 38.5% of gross
    """
    try:
        processor = get_excel_processor()
        
        # Create employee data
        employee = {
            "employee_code": "CALC001",
            "name": "Quick Calculation",
            "email": "test@example.com",
            "monthly_salary": monthly_salary,
            "working_days": working_days,
            "total_working_days": total_working_days,
            "state": state
        }
        
        # Convert processing mode
        proc_option = (
            ProcessingOption.BASIC_ONLY
            if processing_mode == ProcessingMode.BASIC_ONLY
            else ProcessingOption.FULL_STATUTORY
        )
        
        # Calculate
        result = processor.calculate_payroll_for_employee(
            employee=employee,
            processing_option=proc_option
        )
        
        return {
            "success": True,
            "data": result
        }
        
    except Exception as e:
        logger.error(f"Error in single calculation: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/salary-breakdown")
async def get_salary_breakdown_info():
    """Get information about salary breakdown percentages"""
    return {
        "success": True,
        "data": {
            "description": "Salary is broken down into components based on standard Indian percentages",
            "breakdown": {
                "basic_salary": {
                    "percentage": SalaryBreakdown.BASIC_PERCENT,
                    "description": "Base salary component"
                },
                "hra": {
                    "percentage": SalaryBreakdown.HRA_PERCENT,
                    "description": "House Rent Allowance"
                },
                "special_allowance": {
                    "percentage": SalaryBreakdown.SPECIAL_ALLOWANCE_PERCENT,
                    "description": "Special/Flexible allowance"
                }
            },
            "example": {
                "monthly_salary": 20000,
                "basic": 8200,
                "hra": 4100,
                "special_allowance": 7700
            },
            "statutory_deductions": {
                "pf": "12% of Basic (capped at ₹15,000)",
                "esi": "0.75% of Gross (if gross ≤ ₹21,000)",
                "professional_tax": "State-wise (₹0-200/month)",
                "tds": "As per income tax slabs"
            }
        }
    }


@router.get("/email-status")
async def check_email_status():
    """Check if email service is configured"""
    email_service = get_email_service()
    
    return {
        "configured": email_service.is_configured(),
        "smtp_host": email_service.smtp_host,
        "smtp_port": email_service.smtp_port,
        "from_email": email_service.from_email if email_service.is_configured() else "Not configured",
        "message": (
            "Email service is ready to send payslips" 
            if email_service.is_configured() 
            else "Configure SMTP_USER, SMTP_PASSWORD in .env file to enable email"
        )
    }
