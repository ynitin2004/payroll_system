"""
Excel Processing Service for Bulk Payroll
Reads employee data from Excel and processes payroll with email delivery
"""

import os
import io
import logging
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
from dataclasses import dataclass
from enum import Enum

# Excel processing
try:
    import openpyxl
    from openpyxl import Workbook
    OPENPYXL_AVAILABLE = True
except ImportError:
    OPENPYXL_AVAILABLE = False

logger = logging.getLogger(__name__)


class ProcessingOption(str, Enum):
    """Payroll processing options"""
    BASIC_ONLY = "basic_only"  # Only HRA, Basic, Special Allowance
    FULL_STATUTORY = "full_statutory"  # Include EPF, ESI, PT, TDS


@dataclass
class SalaryBreakdown:
    """Salary breakdown percentages based on Indian standards"""
    # Based on: 20000 total -> Basic 8200 (41%), HRA 4100 (20.5%), Special 7700 (38.5%)
    BASIC_PERCENT: float = 41.0
    HRA_PERCENT: float = 20.5
    SPECIAL_ALLOWANCE_PERCENT: float = 38.5
    
    @classmethod
    def calculate(cls, monthly_salary: float) -> Dict[str, float]:
        """Calculate salary components from gross monthly salary"""
        basic = round(monthly_salary * cls.BASIC_PERCENT / 100, 2)
        hra = round(monthly_salary * cls.HRA_PERCENT / 100, 2)
        special_allowance = round(monthly_salary * cls.SPECIAL_ALLOWANCE_PERCENT / 100, 2)
        
        # Adjust for rounding differences
        total = basic + hra + special_allowance
        if total != monthly_salary:
            special_allowance += (monthly_salary - total)
        
        return {
            "basic_salary": basic,
            "hra": hra,
            "special_allowance": round(special_allowance, 2),
            "gross_salary": monthly_salary
        }


class ExcelPayrollProcessor:
    """Process payroll from Excel file uploads"""
    
    # Expected column mappings (case-insensitive)
    COLUMN_MAPPINGS = {
        'monthly_salary': ['monthly salary', 'monthly package', 'salary', 'gross salary', 'ctc', 'monthly ctc', 'package'],
        'working_days': ['working days', 'days worked', 'attendance', 'total days', 'days present', 'present days'],
        'email': ['email', 'email id', 'email address', 'gmail', 'mail', 'e-mail'],
        'name': ['name', 'employee name', 'full name', 'emp name'],
        'employee_code': ['employee code', 'emp code', 'employee id', 'emp id', 'code', 'id'],
        'total_working_days': ['total working days', 'month days', 'calendar days', 'working days in month'],
        'state': ['state', 'location', 'work state']
    }
    
    def __init__(self):
        if not OPENPYXL_AVAILABLE:
            raise ImportError("openpyxl is required for Excel processing. Install it with: pip install openpyxl")
    
    def _normalize_column_name(self, col_name: str) -> str:
        """Normalize column name for matching"""
        return col_name.strip().lower().replace('_', ' ').replace('-', ' ')
    
    def _find_column_index(self, headers: List[str], field_name: str) -> Optional[int]:
        """Find column index for a field name"""
        possible_names = self.COLUMN_MAPPINGS.get(field_name, [field_name])
        
        for idx, header in enumerate(headers):
            normalized_header = self._normalize_column_name(header)
            for possible_name in possible_names:
                if normalized_header == possible_name or possible_name in normalized_header:
                    return idx
        
        return None
    
    def parse_excel_file(self, file_content: bytes) -> Tuple[List[Dict[str, Any]], List[str]]:
        """
        Parse Excel file and extract employee data
        
        Args:
            file_content: Excel file content as bytes
            
        Returns:
            Tuple of (list of employee records, list of validation errors)
        """
        errors = []
        employees = []
        
        try:
            # Load workbook from bytes
            wb = openpyxl.load_workbook(io.BytesIO(file_content), data_only=True)
            ws = wb.active
            
            # Get headers from first row
            headers = []
            for cell in ws[1]:
                headers.append(str(cell.value) if cell.value else '')
            
            logger.info(f"📊 Excel headers found: {headers}")
            
            # Find required columns
            salary_col = self._find_column_index(headers, 'monthly_salary')
            working_days_col = self._find_column_index(headers, 'working_days')
            email_col = self._find_column_index(headers, 'email')
            name_col = self._find_column_index(headers, 'name')
            emp_code_col = self._find_column_index(headers, 'employee_code')
            total_days_col = self._find_column_index(headers, 'total_working_days')
            state_col = self._find_column_index(headers, 'state')
            
            # Validate required columns
            if salary_col is None:
                errors.append("Required column 'Monthly Salary' not found")
            if working_days_col is None:
                errors.append("Required column 'Working Days' (attendance) not found")
            if email_col is None:
                errors.append("Required column 'Email' not found")
            
            if errors:
                return [], errors
            
            # Process data rows
            for row_idx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
                try:
                    # Skip empty rows
                    if not any(row):
                        continue
                    
                    # Extract values
                    monthly_salary = row[salary_col] if salary_col is not None else None
                    working_days = row[working_days_col] if working_days_col is not None else None
                    email = row[email_col] if email_col is not None else None
                    name = row[name_col] if name_col is not None else None
                    emp_code = row[emp_code_col] if emp_code_col is not None else None
                    total_days = row[total_days_col] if total_days_col is not None else 26  # Default 26 days
                    state = row[state_col] if state_col is not None else "MH"  # Default Maharashtra
                    
                    # Validate row data
                    row_errors = []
                    
                    if not monthly_salary or not isinstance(monthly_salary, (int, float)) or monthly_salary <= 0:
                        row_errors.append(f"Invalid salary value")
                    
                    if not working_days or not isinstance(working_days, (int, float)) or working_days < 0:
                        row_errors.append(f"Invalid working days")
                    
                    if not email or '@' not in str(email):
                        row_errors.append(f"Invalid email address")
                    
                    if row_errors:
                        errors.append(f"Row {row_idx}: {', '.join(row_errors)}")
                        continue
                    
                    # Create employee record
                    employee = {
                        "row_number": row_idx,
                        "employee_code": str(emp_code) if emp_code else f"EMP{row_idx:04d}",
                        "name": str(name) if name else f"Employee {row_idx}",
                        "email": str(email).strip().lower(),
                        "monthly_salary": float(monthly_salary),
                        "working_days": int(working_days),
                        "total_working_days": int(total_days) if total_days else 26,
                        "state": str(state) if state else "MH"
                    }
                    
                    employees.append(employee)
                    
                except Exception as e:
                    errors.append(f"Row {row_idx}: Error processing - {str(e)}")
            
            logger.info(f"✅ Parsed {len(employees)} employees from Excel")
            
            return employees, errors
            
        except Exception as e:
            logger.error(f"❌ Error parsing Excel file: {e}")
            errors.append(f"Failed to parse Excel file: {str(e)}")
            return [], errors
    
    def calculate_payroll_for_employee(
        self,
        employee: Dict[str, Any],
        processing_option: ProcessingOption = ProcessingOption.FULL_STATUTORY,
        calculator = None
    ) -> Dict[str, Any]:
        """
        Calculate payroll for a single employee from Excel data
        
        Args:
            employee: Employee data dict from Excel
            processing_option: Whether to include full statutory deductions
            calculator: NOT USED - calculations done inline
            
        Returns:
            Complete payroll calculation result
        """
        monthly_salary = employee['monthly_salary']
        working_days = employee['working_days']
        total_working_days = employee.get('total_working_days', 26)
        state = employee.get('state', 'MH')
        
        # Calculate salary breakdown
        breakdown = SalaryBreakdown.calculate(monthly_salary)
        
        basic_salary = breakdown['basic_salary']
        hra = breakdown['hra']
        special_allowance = breakdown['special_allowance']
        gross_salary = breakdown['gross_salary']
        
        # Calculate LOP if applicable
        lop_days = max(0, total_working_days - working_days)
        lop_deduction = 0
        if lop_days > 0:
            per_day_salary = gross_salary / total_working_days
            lop_deduction = round(per_day_salary * lop_days, 2)
        
        # Adjusted gross after LOP
        adjusted_gross = gross_salary - lop_deduction
        
        # Initialize deductions
        pf_employee = 0
        pf_employer = 0
        esi_employee = 0
        esi_employer = 0
        professional_tax = 0
        tds = 0
        gratuity_provision = 0
        
        # Calculate statutory deductions if full processing selected
        if processing_option == ProcessingOption.FULL_STATUTORY:
            # PF: 12% of basic (capped at 15000)
            pf_base = min(basic_salary, 15000)
            pf_employee = round(pf_base * 0.12, 2)
            pf_employer = pf_employee
            
            # ESI: Only if gross <= 21000
            if adjusted_gross <= 21000:
                esi_employee = round(adjusted_gross * 0.0075, 2)
                esi_employer = round(adjusted_gross * 0.0325, 2)
            
            # Professional Tax (state-wise)
            pt_slabs = {
                'MH': [(0, 7500, 0), (7501, 10000, 175), (10001, None, 200)],
                'KA': [(0, 15000, 0), (15001, None, 200)],
                'TN': [(0, 21000, 0), (21001, 30000, 100), (30001, 45000, 235), (45001, 60000, 510), (60001, 75000, 760), (75001, None, 1095)],
                'DL': [(0, None, 0)],  # No PT in Delhi
                'WB': [(0, 10000, 0), (10001, 15000, 110), (15001, 25000, 130), (25001, 40000, 150), (40001, None, 200)],
                'GJ': [(0, 6000, 0), (6001, 9000, 80), (9001, 12000, 150), (12001, None, 200)],
                'AP': [(0, 15000, 0), (15001, 20000, 150), (20001, None, 200)],
                'TG': [(0, 15000, 0), (15001, 20000, 150), (20001, None, 200)]
            }
            
            slabs = pt_slabs.get(state, pt_slabs['MH'])
            for slab in slabs:
                min_sal, max_sal, pt = slab
                if adjusted_gross >= min_sal:
                    if max_sal is None or adjusted_gross <= max_sal:
                        professional_tax = pt
                        break
            
            # TDS (simplified monthly estimate using new regime)
            annual_gross = adjusted_gross * 12
            standard_deduction = 50000
            taxable_income = max(0, annual_gross - standard_deduction)
            
            # New regime slabs FY 2024-25
            tax = 0
            if taxable_income > 1500000:
                tax += (taxable_income - 1500000) * 0.30
                taxable_income = 1500000
            if taxable_income > 1200000:
                tax += (taxable_income - 1200000) * 0.20
                taxable_income = 1200000
            if taxable_income > 1000000:
                tax += (taxable_income - 1000000) * 0.15
                taxable_income = 1000000
            if taxable_income > 700000:
                tax += (taxable_income - 700000) * 0.10
                taxable_income = 700000
            if taxable_income > 300000:
                tax += (taxable_income - 300000) * 0.05
            
            # Rebate under 87A (if income <= 7L)
            if annual_gross <= 700000:
                tax = 0
            
            # Add cess
            tax_with_cess = tax * 1.04
            tds = round(tax_with_cess / 12, 2)
            
            # Gratuity provision: 4.81%
            gratuity_provision = round(basic_salary * 0.0481, 2)
        
        # Calculate totals
        total_deductions = pf_employee + esi_employee + professional_tax + tds + lop_deduction
        net_salary = gross_salary - total_deductions
        
        # Employer cost
        employer_cost = gross_salary + pf_employer + esi_employer + gratuity_provision
        
        return {
            "employee_code": employee['employee_code'],
            "name": employee['name'],
            "email": employee['email'],
            "month_year": datetime.now().strftime('%B %Y'),
            
            # Earnings
            "basic_salary": basic_salary,
            "hra": hra,
            "special_allowance": special_allowance,
            "other_allowances": 0,
            "gross_salary": gross_salary,
            
            # Attendance
            "days_worked": working_days,
            "total_working_days": total_working_days,
            "lop_days": lop_days,
            "lop_deduction": lop_deduction,
            
            # Deductions
            "pf_employee": pf_employee,
            "pf_employer": pf_employer,
            "esi_employee": esi_employee,
            "esi_employer": esi_employer,
            "professional_tax": professional_tax,
            "tds": tds,
            "total_deductions": total_deductions,
            
            # Net
            "net_salary": round(net_salary, 2),
            "gratuity_provision": gratuity_provision,
            "employer_cost": round(employer_cost, 2),
            
            # Processing info
            "processing_option": processing_option.value,
            "state": state,
            "breakdown_percentages": {
                "basic": SalaryBreakdown.BASIC_PERCENT,
                "hra": SalaryBreakdown.HRA_PERCENT,
                "special_allowance": SalaryBreakdown.SPECIAL_ALLOWANCE_PERCENT
            }
        }
    
    def process_bulk_payroll(
        self,
        employees: List[Dict[str, Any]],
        processing_option: ProcessingOption = ProcessingOption.FULL_STATUTORY,
        calculator = None
    ) -> Dict[str, Any]:
        """
        Process payroll for all employees from Excel
        
        Args:
            employees: List of employee data from Excel
            processing_option: Whether to include full statutory deductions
            calculator: IndiaPayrollCalculator instance (optional)
            
        Returns:
            Complete processing results with summary
        """
        results = []
        total_gross = 0
        total_deductions = 0
        total_net = 0
        errors = []
        
        for emp in employees:
            try:
                payroll = self.calculate_payroll_for_employee(
                    employee=emp,
                    processing_option=processing_option,
                    calculator=calculator
                )
                
                results.append({
                    "employee_data": {
                        "name": emp['name'],
                        "employee_code": emp['employee_code'],
                        "email": emp['email']
                    },
                    "payroll_data": payroll,
                    "email": emp['email']
                })
                
                total_gross += payroll['gross_salary']
                total_deductions += payroll['total_deductions']
                total_net += payroll['net_salary']
                
            except Exception as e:
                errors.append({
                    "employee": emp.get('name', emp.get('email', 'Unknown')),
                    "error": str(e)
                })
        
        return {
            "success": True,
            "processed_count": len(results),
            "failed_count": len(errors),
            "summary": {
                "total_gross_salary": round(total_gross, 2),
                "total_deductions": round(total_deductions, 2),
                "total_net_salary": round(total_net, 2),
                "processing_option": processing_option.value
            },
            "results": results,
            "errors": errors
        }
    
    def generate_sample_excel(self) -> bytes:
        """Generate a sample Excel template for payroll upload"""
        
        wb = Workbook()
        ws = wb.active
        ws.title = "Payroll Data"
        
        # Headers
        headers = [
            "Employee Code",
            "Name",
            "Email",
            "Monthly Salary",
            "Working Days",
            "Total Working Days",
            "State"
        ]
        
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = openpyxl.styles.Font(bold=True)
            cell.fill = openpyxl.styles.PatternFill(start_color="366092", end_color="366092", fill_type="solid")
            cell.font = openpyxl.styles.Font(bold=True, color="FFFFFF")
        
        # Sample data
        sample_data = [
            ["EMP001", "Rahul Sharma", "rahul.sharma@example.com", 20000, 26, 26, "MH"],
            ["EMP002", "Priya Patel", "priya.patel@example.com", 35000, 24, 26, "KA"],
            ["EMP003", "Amit Kumar", "amit.kumar@example.com", 50000, 26, 26, "DL"],
            ["EMP004", "Sneha Gupta", "sneha.gupta@example.com", 25000, 22, 26, "MH"],
            ["EMP005", "Vikram Singh", "vikram.singh@example.com", 45000, 26, 26, "TN"],
        ]
        
        for row_idx, row_data in enumerate(sample_data, 2):
            for col_idx, value in enumerate(row_data, 1):
                ws.cell(row=row_idx, column=col_idx, value=value)
        
        # Adjust column widths
        column_widths = [15, 20, 30, 15, 15, 20, 10]
        for col_idx, width in enumerate(column_widths, 1):
            ws.column_dimensions[openpyxl.utils.get_column_letter(col_idx)].width = width
        
        # Save to bytes
        output = io.BytesIO()
        wb.save(output)
        output.seek(0)
        
        return output.getvalue()


# Singleton instance
excel_processor = ExcelPayrollProcessor() if OPENPYXL_AVAILABLE else None


def get_excel_processor() -> ExcelPayrollProcessor:
    """Get Excel processor instance"""
    if excel_processor is None:
        raise ImportError("openpyxl is required. Install it with: pip install openpyxl")
    return excel_processor
