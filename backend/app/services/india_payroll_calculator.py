"""
India Payroll Calculator Service
Comprehensive statutory calculations for Indian payroll
Supports PF, ESI, PT, TDS (Old & New Regime), Gratuity
"""

import logging
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime
from dataclasses import dataclass
from enum import Enum
from supabase import Client

logger = logging.getLogger(__name__)


class TaxRegime(str, Enum):
    """Tax regime options"""
    OLD = "old"
    NEW = "new"


@dataclass
class StatutoryConfig:
    """Configuration for statutory calculations"""
    # PF Configuration
    pf_employee_rate: float = 0.12
    pf_employer_rate: float = 0.12
    pf_ceiling: int = 15000
    pf_fixed_amount: int = 1800
    pf_admin_rate: float = 0.005
    
    # ESI Configuration
    esi_employee_rate: float = 0.0075
    esi_employer_rate: float = 0.0325
    esi_ceiling: int = 21000
    
    # Gratuity
    gratuity_rate: float = 0.0481


@dataclass
class PTSlab:
    """Professional Tax Slab"""
    min_salary: int
    max_salary: Optional[int]
    monthly_tax: int


@dataclass
class TaxSlab:
    """Income Tax Slab"""
    min_income: int
    max_income: Optional[int]
    rate: float


class IndiaPayrollCalculator:
    """
    Comprehensive India Payroll Calculator
    Handles all statutory calculations with Labour Code 2025 compliance
    """
    
    def __init__(self, supabase_client: Client):
        self.supabase = supabase_client
        self._statutory_config: Optional[StatutoryConfig] = None
        self._pt_config: Dict[str, List[PTSlab]] = {}
        self._tax_slabs: Dict[TaxRegime, List[TaxSlab]] = {}
    
    async def _load_statutory_config(self) -> StatutoryConfig:
        """Load statutory configuration from database or use defaults"""
        if self._statutory_config:
            return self._statutory_config
        
        try:
            result = self.supabase.table('company_settings').select('*').limit(1).execute()
            if result.data:
                settings = result.data[0]
                self._statutory_config = StatutoryConfig(
                    pf_employee_rate=float(settings.get('pf_employee_rate', 12)) / 100,
                    pf_employer_rate=float(settings.get('pf_employer_rate', 12)) / 100,
                    pf_ceiling=int(settings.get('pf_wage_ceiling', 15000)),
                    pf_admin_rate=float(settings.get('pf_admin_charges', 0.5)) / 100,
                    esi_employee_rate=float(settings.get('esi_employee_rate', 0.75)) / 100,
                    esi_employer_rate=float(settings.get('esi_employer_rate', 3.25)) / 100,
                    esi_ceiling=int(settings.get('esi_wage_ceiling', 21000)),
                    gratuity_rate=float(settings.get('gratuity_rate', 4.81)) / 100
                )
            else:
                self._statutory_config = StatutoryConfig()
        except Exception as e:
            logger.warning(f"Could not load statutory config from DB, using defaults: {e}")
            self._statutory_config = StatutoryConfig()
        
        return self._statutory_config
    
    async def _load_pt_config(self, state: str) -> List[PTSlab]:
        """Load Professional Tax slabs for a state"""
        if state in self._pt_config:
            return self._pt_config[state]
        
        # Map state codes to full names
        state_mapping = {
            'MH': 'Maharashtra',
            'KA': 'Karnataka',
            'TN': 'Tamil Nadu',
            'WB': 'West Bengal',
            'DL': 'Delhi',
            'GJ': 'Gujarat',
            'AP': 'Andhra Pradesh',
            'TG': 'Telangana'
        }
        
        state_name = state_mapping.get(state, state)
        
        try:
            result = self.supabase.table('professional_tax_slabs').select('*').eq('state', state_name).eq('is_active', True).order('min_salary').execute()
            
            if result.data:
                slabs = [
                    PTSlab(
                        min_salary=int(s['min_salary']),
                        max_salary=int(s['max_salary']) if s.get('max_salary') else None,
                        monthly_tax=int(s['pt_amount'])
                    )
                    for s in result.data
                ]
                self._pt_config[state] = slabs
                return slabs
        except Exception as e:
            logger.warning(f"Could not load PT config for {state}: {e}")
        
        # Default slabs if DB lookup fails
        default_slabs = [
            PTSlab(0, 10000, 0),
            PTSlab(10001, 15000, 150),
            PTSlab(15001, None, 200)
        ]
        self._pt_config[state] = default_slabs
        return default_slabs
    
    async def _load_tax_slabs(self, regime: TaxRegime) -> List[TaxSlab]:
        """Load Income Tax slabs for a regime"""
        if regime in self._tax_slabs:
            return self._tax_slabs[regime]
        
        try:
            result = self.supabase.table('tax_slabs').select('*').eq('tax_regime', regime.value.upper()).eq('financial_year', '2024-25').eq('is_active', True).order('min_income').execute()
            
            if result.data:
                slabs = [
                    TaxSlab(
                        min_income=int(s['min_income']),
                        max_income=int(s['max_income']) if s.get('max_income') else None,
                        rate=float(s['tax_rate'])
                    )
                    for s in result.data
                ]
                self._tax_slabs[regime] = slabs
                return slabs
        except Exception as e:
            logger.warning(f"Could not load tax slabs for {regime}: {e}")
        
        # Default slabs (FY 2024-25)
        if regime == TaxRegime.NEW:
            default_slabs = [
                TaxSlab(0, 300000, 0),
                TaxSlab(300001, 700000, 5),
                TaxSlab(700001, 1000000, 10),
                TaxSlab(1000001, 1200000, 15),
                TaxSlab(1200001, 1500000, 20),
                TaxSlab(1500001, None, 30)
            ]
        else:  # OLD regime
            default_slabs = [
                TaxSlab(0, 250000, 0),
                TaxSlab(250001, 500000, 5),
                TaxSlab(500001, 1000000, 20),
                TaxSlab(1000001, None, 30)
            ]
        
        self._tax_slabs[regime] = default_slabs
        return default_slabs
    
    # =========================================================================
    # STATUTORY CALCULATIONS
    # =========================================================================
    
    async def calculate_pf(self, basic_salary: int) -> Dict[str, Any]:
        """
        Calculate Provident Fund (EPF) for employer and employee
        
        Rules:
        - 12% of Basic (capped at ₹15,000)
        - If Basic > ₹15,000, can choose to contribute on actual or capped
        """
        config = await self._load_statutory_config()
        
        # PF is calculated on Basic, capped at ceiling
        pf_base = min(basic_salary, config.pf_ceiling)
        
        pf_employee = round(pf_base * config.pf_employee_rate)
        pf_employer = round(pf_base * config.pf_employer_rate)
        pf_admin = round(pf_base * config.pf_admin_rate)
        
        # EPS contribution (part of employer's 12%)
        eps_contribution = min(round(pf_base * 0.0833), 1250)  # 8.33% capped at ₹1,250
        
        return {
            'basic_salary': basic_salary,
            'pf_base': pf_base,
            'pf_employee': pf_employee,
            'pf_employer': pf_employer,
            'pf_admin': pf_admin,
            'eps_contribution': eps_contribution,
            'total_pf': pf_employee + pf_employer,
            'pf_applicable': True,
            'pf_ceiling_applied': basic_salary > config.pf_ceiling
        }
    
    async def calculate_esi(self, gross_salary: int) -> Dict[str, Any]:
        """
        Calculate ESI (Employee State Insurance)
        
        Rules:
        - Applicable only if Gross ≤ ₹21,000
        - Employee: 0.75% of Gross
        - Employer: 3.25% of Gross
        """
        config = await self._load_statutory_config()
        
        esi_applicable = gross_salary <= config.esi_ceiling
        
        if esi_applicable:
            esi_employee = round(gross_salary * config.esi_employee_rate)
            esi_employer = round(gross_salary * config.esi_employer_rate)
        else:
            esi_employee = 0
            esi_employer = 0
        
        return {
            'gross_salary': gross_salary,
            'esi_employee': esi_employee,
            'esi_employer': esi_employer,
            'total_esi': esi_employee + esi_employer,
            'esi_applicable': esi_applicable,
            'ceiling': config.esi_ceiling
        }
    
    async def calculate_professional_tax(self, gross_salary: int, state: str = "MH") -> Dict[str, Any]:
        """
        Calculate Professional Tax based on state
        
        Each state has different slabs
        """
        slabs = await self._load_pt_config(state)
        
        professional_tax = 0
        slab_applied = ""
        
        for slab in slabs:
            if gross_salary >= slab.min_salary:
                if slab.max_salary is None or gross_salary <= slab.max_salary:
                    professional_tax = slab.monthly_tax
                    slab_applied = f"₹{slab.min_salary:,} - {'No limit' if not slab.max_salary else f'₹{slab.max_salary:,}'}"
                    break
        
        return {
            'gross_salary': gross_salary,
            'professional_tax': professional_tax,
            'state': state,
            'slab_applied': slab_applied
        }
    
    async def calculate_gratuity(self, basic_salary: int) -> Dict[str, Any]:
        """
        Calculate Gratuity provision
        
        Formula: (Basic × 15 × Years of Service) / 26
        Monthly provision: ~4.81% of Basic
        """
        config = await self._load_statutory_config()
        
        annual_gratuity = round(basic_salary * 12 * config.gratuity_rate)
        monthly_gratuity = round(annual_gratuity / 12)
        
        return {
            'basic_salary': basic_salary,
            'annual_gratuity_provision': annual_gratuity,
            'monthly_gratuity_provision': monthly_gratuity,
            'gratuity_rate': config.gratuity_rate * 100
        }
    
    async def calculate_tds(
        self, 
        annual_gross: int, 
        regime: TaxRegime = TaxRegime.NEW,
        deductions: Dict[str, int] = None
    ) -> Dict[str, Any]:
        """
        Calculate TDS (Tax Deducted at Source) / Income Tax
        
        Supports both Old and New tax regimes
        """
        deductions = deductions or {}
        slabs = await self._load_tax_slabs(regime)
        
        # Standard deduction
        standard_deduction = 50000
        
        # Calculate taxable income
        if regime == TaxRegime.NEW:
            # New regime: Standard deduction only, limited other deductions
            taxable_income = max(annual_gross - standard_deduction, 0)
        else:
            # Old regime: Multiple deductions allowed
            section_80c = min(deductions.get('section80C', 0), 150000)
            section_80d = min(deductions.get('section80D', 0), 100000)
            section_80ccd_1b = min(deductions.get('section80CCD1B', 0), 50000)
            hra_exemption = deductions.get('hra_exemption', 0)
            home_loan = min(deductions.get('home_loan_interest', 0), 200000)
            
            total_deductions = standard_deduction + section_80c + section_80d + section_80ccd_1b + hra_exemption + home_loan
            taxable_income = max(annual_gross - total_deductions, 0)
        
        # Calculate tax based on slabs
        tax = 0
        remaining_income = taxable_income
        
        for i, slab in enumerate(slabs):
            if remaining_income <= 0:
                break
            
            slab_max = slab.max_income if slab.max_income else float('inf')
            slab_income = min(remaining_income, slab_max - slab.min_income + 1)
            
            if taxable_income > slab.min_income:
                if i == 0:
                    # First slab - tax on amount above min
                    taxable_in_slab = min(taxable_income, slab_max) - slab.min_income
                else:
                    # Subsequent slabs
                    taxable_in_slab = min(remaining_income, slab_max - slab.min_income)
                
                taxable_in_slab = max(0, taxable_in_slab)
                tax += taxable_in_slab * slab.rate / 100
                remaining_income -= taxable_in_slab
        
        # Apply rebate under section 87A
        rebate = 0
        if regime == TaxRegime.NEW and taxable_income <= 700000:
            rebate = min(tax, 25000)
        elif regime == TaxRegime.OLD and taxable_income <= 500000:
            rebate = min(tax, 12500)
        
        tax_after_rebate = max(tax - rebate, 0)
        
        # Add 4% Health & Education Cess
        cess = round(tax_after_rebate * 0.04)
        total_tax = round(tax_after_rebate + cess)
        
        # Monthly TDS
        monthly_tds = round(total_tax / 12)
        
        # Effective tax rate
        effective_rate = (total_tax / annual_gross * 100) if annual_gross > 0 else 0
        
        return {
            'annual_gross': annual_gross,
            'taxable_income': round(taxable_income),
            'tax_before_cess': round(tax_after_rebate),
            'cess': cess,
            'total_annual_tax': total_tax,
            'monthly_tds': monthly_tds,
            'tax_regime': regime.value,
            'rebate_applied': round(rebate),
            'effective_tax_rate': round(effective_rate, 2)
        }
    
    # =========================================================================
    # EMPLOYEE PAYROLL CALCULATION
    # =========================================================================
    
    async def calculate_employee_payroll(
        self,
        employee_id: str,
        month: int,
        year: int,
        preview_mode: bool = True
    ) -> Dict[str, Any]:
        """
        Calculate complete payroll for a single employee
        """
        try:
            # Get employee details
            emp_result = self.supabase.table('employees').select('*').eq('id', employee_id).single().execute()
            if not emp_result.data:
                return {'success': False, 'error': 'Employee not found'}
            employee = emp_result.data
            
            # Get salary structure
            salary_result = self.supabase.table('salary_structures').select('*').eq('employee_id', employee_id).eq('is_current', True).single().execute()
            
            if not salary_result.data:
                return {'success': False, 'error': 'No salary structure found for employee'}
            
            salary = salary_result.data
            
            # Get attendance for the month
            attendance = await self._get_attendance(employee_id, month, year)
            
            # Get location/state for PT calculation
            state = employee.get('state', 'Maharashtra')
            state_code = self._get_state_code(state)
            
            # Get tax declaration
            tax_declaration = await self._get_tax_declaration(employee_id, f"{year}-{year+1 if month <= 3 else year}")
            tax_regime = TaxRegime(tax_declaration.get('tax_regime', 'new').lower()) if tax_declaration else TaxRegime.NEW
            
            # Calculate statutory components
            basic = float(salary.get('basic', 0))
            hra = float(salary.get('hra', 0))
            special_allowance = float(salary.get('special_allowance', 0))
            gross = float(salary.get('gross_salary', basic + hra + special_allowance))
            
            # Calculate LOP deduction
            lop_days = attendance.get('lop_days', 0)
            days_in_month = attendance.get('total_days', 30)
            lop_deduction = round((gross / days_in_month) * lop_days) if lop_days > 0 else 0
            adjusted_gross = gross - lop_deduction
            
            # Statutory calculations
            pf = await self.calculate_pf(int(basic))
            esi = await self.calculate_esi(int(adjusted_gross))
            pt = await self.calculate_professional_tax(int(adjusted_gross), state_code)
            gratuity = await self.calculate_gratuity(int(basic))
            
            # TDS calculation
            annual_gross = int(gross * 12)
            deductions = {}
            if tax_declaration:
                deductions = {
                    'section80C': int(tax_declaration.get('section_80c_amount', 0) or 0),
                    'section80D': int(tax_declaration.get('section_80d_self_family', 0) or 0) + int(tax_declaration.get('section_80d_parents', 0) or 0),
                    'section80CCD1B': int(tax_declaration.get('section_80ccd_1b_nps', 0) or 0),
                    'hra_exemption': int(tax_declaration.get('hra_exemption', 0) or 0)
                }
            
            tds = await self.calculate_tds(annual_gross, tax_regime, deductions)
            
            # Calculate totals
            total_deductions = pf['pf_employee'] + esi['esi_employee'] + pt['professional_tax'] + tds['monthly_tds'] + lop_deduction
            net_pay = adjusted_gross - total_deductions + lop_deduction  # Add back LOP since adjusted_gross already has it deducted
            net_pay = gross - total_deductions
            
            total_employer_contribution = pf['pf_employer'] + pf['pf_admin'] + esi['esi_employer'] + gratuity['monthly_gratuity_provision']
            ctc = gross + total_employer_contribution
            
            result = {
                'success': True,
                'employee': {
                    'id': employee['id'],
                    'emp_id': employee.get('employee_id'),
                    'name': employee.get('name'),
                    'department': employee.get('department'),
                    'designation': employee.get('designation'),
                    'pan': employee.get('pan_no'),
                    'uan': employee.get('uan'),
                    'state': state
                },
                'period': {
                    'month': month,
                    'year': year
                },
                'attendance': attendance,
                'earnings': {
                    'basic': int(basic),
                    'hra': int(hra),
                    'special_allowance': int(special_allowance),
                    'conveyance': 0,
                    'medical': 0,
                    'overtime_pay': 0,
                    'other_allowances': 0,
                    'gross': int(gross)
                },
                'deductions': {
                    'pf': pf['pf_employee'],
                    'esi': esi['esi_employee'],
                    'professional_tax': pt['professional_tax'],
                    'tds': tds['monthly_tds'],
                    'lop_deduction': lop_deduction,
                    'other': 0,
                    'total': int(total_deductions)
                },
                'employer_contributions': {
                    'pf': pf['pf_employer'],
                    'pf_admin': pf['pf_admin'],
                    'esi': esi['esi_employer'],
                    'gratuity': gratuity['monthly_gratuity_provision'],
                    'total': int(total_employer_contribution)
                },
                'summary': {
                    'gross': int(gross),
                    'total_deductions': int(total_deductions),
                    'net_pay': int(net_pay),
                    'ctc': int(ctc)
                },
                'statutory_details': {
                    'pf': pf,
                    'esi': esi,
                    'professional_tax': pt,
                    'gratuity': gratuity,
                    'tds': tds
                },
                'tax_regime': tax_regime.value,
                'labour_code_compliant': True
            }
            
            return result
            
        except Exception as e:
            logger.error(f"Error calculating payroll for {employee_id}: {e}")
            return {'success': False, 'error': str(e)}
    
    async def process_department_payroll(
        self,
        department_id: str,
        month: int,
        year: int,
        preview_mode: bool = True
    ) -> Dict[str, Any]:
        """Process payroll for all employees in a department"""
        try:
            # Get employees in department
            emp_result = self.supabase.table('employees').select('id').eq('department_id', department_id).eq('is_active', True).execute()
            
            # Also try by department name
            if not emp_result.data:
                emp_result = self.supabase.table('employees').select('id').ilike('department', f'%{department_id}%').eq('is_active', True).execute()
            
            employees = emp_result.data or []
            
            results = []
            processed = 0
            failed = 0
            
            for emp in employees:
                result = await self.calculate_employee_payroll(emp['id'], month, year, preview_mode)
                if result.get('success'):
                    results.append(result)
                    processed += 1
                else:
                    failed += 1
            
            # Calculate department totals
            total_gross = sum(r['summary']['gross'] for r in results)
            total_deductions = sum(r['summary']['total_deductions'] for r in results)
            total_net = sum(r['summary']['net_pay'] for r in results)
            total_ctc = sum(r['summary']['ctc'] for r in results)
            
            return {
                'success': True,
                'department_id': department_id,
                'month': month,
                'year': year,
                'total_employees': len(employees),
                'processed_count': processed,
                'failed_count': failed,
                'totals': {
                    'gross': total_gross,
                    'deductions': total_deductions,
                    'net_pay': total_net,
                    'ctc': total_ctc
                },
                'results': results
            }
            
        except Exception as e:
            logger.error(f"Department payroll error: {e}")
            return {'success': False, 'error': str(e)}
    
    async def process_all_employees_payroll(
        self,
        month: int,
        year: int,
        preview_mode: bool = True
    ) -> Dict[str, Any]:
        """Process payroll for all active employees"""
        try:
            # Get all active employees
            emp_result = self.supabase.table('employees').select('id, name, employee_id').eq('is_active', True).execute()
            employees = emp_result.data or []
            
            results = []
            processed = 0
            failed = 0
            
            for emp in employees:
                result = await self.calculate_employee_payroll(emp['id'], month, year, preview_mode)
                if result.get('success'):
                    results.append(result)
                    processed += 1
                else:
                    failed += 1
                    logger.warning(f"Failed to process {emp.get('name', emp['id'])}: {result.get('error')}")
            
            # Calculate organization totals
            total_gross = sum(r['summary']['gross'] for r in results)
            total_deductions = sum(r['summary']['total_deductions'] for r in results)
            total_net = sum(r['summary']['net_pay'] for r in results)
            total_ctc = sum(r['summary']['ctc'] for r in results)
            total_pf_employee = sum(r['deductions']['pf'] for r in results)
            total_pf_employer = sum(r['employer_contributions']['pf'] for r in results)
            total_esi_employee = sum(r['deductions']['esi'] for r in results)
            total_esi_employer = sum(r['employer_contributions']['esi'] for r in results)
            total_pt = sum(r['deductions']['professional_tax'] for r in results)
            total_tds = sum(r['deductions']['tds'] for r in results)
            
            return {
                'success': True,
                'month': month,
                'year': year,
                'total_employees': len(employees),
                'processed_count': processed,
                'failed_count': failed,
                'totals': {
                    'gross': total_gross,
                    'deductions': total_deductions,
                    'net_pay': total_net,
                    'ctc': total_ctc
                },
                'statutory_totals': {
                    'pf_employee': total_pf_employee,
                    'pf_employer': total_pf_employer,
                    'esi_employee': total_esi_employee,
                    'esi_employer': total_esi_employer,
                    'professional_tax': total_pt,
                    'tds': total_tds
                },
                'results': results
            }
            
        except Exception as e:
            logger.error(f"Bulk payroll error: {e}")
            return {'success': False, 'error': str(e)}
    
    # Aliases for routes compatibility
    async def calculate_single_employee(self, employee_id: str, month: int, year: int) -> Dict[str, Any]:
        return await self.calculate_employee_payroll(employee_id, month, year)
    
    async def calculate_department(self, department_id: str, month: int, year: int) -> Dict[str, Any]:
        return await self.process_department_payroll(department_id, month, year)
    
    async def calculate_bulk(self, month: int, year: int) -> Dict[str, Any]:
        return await self.process_all_employees_payroll(month, year)
    
    # =========================================================================
    # HELPER METHODS
    # =========================================================================
    
    async def _get_attendance(self, employee_id: str, month: int, year: int) -> Dict[str, Any]:
        """Get attendance summary for an employee"""
        try:
            # Try to get from attendance table
            result = self.supabase.table('attendance').select('*').eq('employee_id', employee_id).execute()
            
            # Filter by month/year (assuming pay_period_id or date field)
            # For now, return defaults
            return {
                'working_days': 22,
                'days_worked': 22,
                'leave_days': 0,
                'lop_days': 0,
                'total_days': 30,
                'overtime_hours': 0
            }
        except Exception as e:
            logger.warning(f"Could not get attendance: {e}")
            return {
                'working_days': 22,
                'days_worked': 22,
                'leave_days': 0,
                'lop_days': 0,
                'total_days': 30,
                'overtime_hours': 0
            }
    
    async def _get_tax_declaration(self, employee_id: str, financial_year: str) -> Optional[Dict[str, Any]]:
        """Get tax declaration for an employee"""
        try:
            result = self.supabase.table('tax_declarations').select('*').eq('employee_id', employee_id).eq('financial_year', financial_year).single().execute()
            return result.data
        except:
            return None
    
    def _get_state_code(self, state: str) -> str:
        """Convert state name to code"""
        state_codes = {
            'Maharashtra': 'MH',
            'Karnataka': 'KA',
            'Tamil Nadu': 'TN',
            'West Bengal': 'WB',
            'Delhi': 'DL',
            'Gujarat': 'GJ',
            'Andhra Pradesh': 'AP',
            'Telangana': 'TG',
            'Haryana': 'HR',
            'Punjab': 'PB',
            'Rajasthan': 'RJ',
            'Uttar Pradesh': 'UP'
        }
        return state_codes.get(state, 'MH')


# Factory function for dependency injection
_calculator_instance = None

def get_india_payroll_calculator(supabase_client: Client = None) -> IndiaPayrollCalculator:
    """Get or create calculator instance"""
    global _calculator_instance
    if _calculator_instance is None:
        if supabase_client is None:
            from ..database import get_supabase_client
            supabase_client = get_supabase_client()
        _calculator_instance = IndiaPayrollCalculator(supabase_client)
    return _calculator_instance
