"""
PDF Payslip Generator & Bank Export Service
India-compliant payslip generation with all statutory details
"""

import io
import csv
import json
from datetime import datetime
from typing import List, Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

# Optional imports - graceful fallback if not installed
try:
    from reportlab.lib.pagesizes import A4, letter
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch, mm
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
    from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False
    logger.warning("reportlab not installed - PDF generation will be disabled")

try:
    from num2words import num2words
    NUM2WORDS_AVAILABLE = True
except ImportError:
    NUM2WORDS_AVAILABLE = False
    logger.warning("num2words not installed - using fallback number to words converter")


class PayslipGenerator:
    """Generate PDF Payslips with India-compliant format"""
    
    def __init__(self, company_info: Optional[Dict[str, Any]] = None):
        self.company_info = company_info or {
            "name": "Simplify Payroll Pvt Ltd",
            "address": "India",
            "cin": "U72900XX2024PTC000001",
            "pan": "AAHCS0000A",
            "tan": "DELH00000A",
            "logo_url": None
        }
        
        if REPORTLAB_AVAILABLE:
            self.styles = getSampleStyleSheet()
            self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom styles for payslip"""
        if not REPORTLAB_AVAILABLE:
            return
            
        self.styles.add(ParagraphStyle(
            name='CompanyName',
            parent=self.styles['Heading1'],
            fontSize=16,
            textColor=colors.HexColor('#1a365d'),
            alignment=TA_CENTER,
            spaceAfter=6
        ))
        
        self.styles.add(ParagraphStyle(
            name='CompanyAddress',
            parent=self.styles['Normal'],
            fontSize=9,
            textColor=colors.gray,
            alignment=TA_CENTER,
            spaceAfter=12
        ))
        
        self.styles.add(ParagraphStyle(
            name='PayslipTitle',
            parent=self.styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#2d3748'),
            alignment=TA_CENTER,
            spaceBefore=12,
            spaceAfter=12
        ))
        
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading3'],
            fontSize=11,
            textColor=colors.HexColor('#2d3748'),
            spaceBefore=10,
            spaceAfter=6
        ))
        
        self.styles.add(ParagraphStyle(
            name='FooterText',
            parent=self.styles['Normal'],
            fontSize=8,
            textColor=colors.gray,
            alignment=TA_CENTER
        ))
    
    async def generate_payslip(self, payroll_data: Dict[str, Any]) -> bytes:
        """
        Generate a PDF payslip for an employee
        
        Args:
            payroll_data: Complete payroll calculation result
            
        Returns:
            bytes: PDF content
        """
        if not REPORTLAB_AVAILABLE:
            raise ImportError("reportlab is required for PDF generation. Install with: pip install reportlab")
        
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=30,
            leftMargin=30,
            topMargin=30,
            bottomMargin=30
        )
        
        elements = []
        
        # Company Header
        elements.append(Paragraph(self.company_info["name"], self.styles['CompanyName']))
        elements.append(Paragraph(
            f"{self.company_info['address']}<br/>CIN: {self.company_info['cin']} | PAN: {self.company_info['pan']} | TAN: {self.company_info['tan']}",
            self.styles['CompanyAddress']
        ))
        
        # Title with Period
        period = payroll_data.get('period', {})
        month = period.get('month', datetime.now().strftime('%B'))
        year = period.get('year', datetime.now().year)
        elements.append(Paragraph(f"PAYSLIP FOR {str(month).upper()} {year}", self.styles['PayslipTitle']))
        
        # Employee Information Table
        emp = payroll_data.get('employee', {})
        emp_info = [
            ['Employee Name', emp.get('name', 'N/A'), 'Employee ID', emp.get('emp_id', 'N/A')],
            ['Department', emp.get('department', 'N/A'), 'Designation', emp.get('designation', 'N/A')],
            ['Date of Joining', emp.get('date_of_joining', 'N/A'), 'PAN', emp.get('pan', 'N/A')],
            ['Bank Account', emp.get('bank_account', 'N/A'), 'UAN', emp.get('uan', 'N/A')],
        ]
        
        emp_table = Table(emp_info, colWidths=[100, 140, 100, 140])
        emp_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#e2e8f0')),
            ('BACKGROUND', (2, 0), (2, -1), colors.HexColor('#e2e8f0')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#2d3748')),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (2, 0), (2, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e0')),
        ]))
        elements.append(emp_table)
        elements.append(Spacer(1, 15))
        
        # Attendance Summary
        attendance = payroll_data.get('attendance', {})
        elements.append(Paragraph("ATTENDANCE SUMMARY", self.styles['SectionHeader']))
        att_data = [
            ['Working Days', attendance.get('working_days', 0), 'Days Worked', attendance.get('days_worked', 0)],
            ['Leave Taken', attendance.get('leave_days', 0), 'LOP Days', attendance.get('lop_days', 0)],
            ['Overtime Hours', attendance.get('overtime_hours', 0), '', ''],
        ]
        
        att_table = Table(att_data, colWidths=[100, 80, 100, 80])
        att_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f7fafc')),
            ('BACKGROUND', (2, 0), (2, -1), colors.HexColor('#f7fafc')),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (2, 0), (2, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
            ('TOPPADDING', (0, 0), (-1, -1), 5),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e2e8f0')),
        ]))
        elements.append(att_table)
        elements.append(Spacer(1, 15))
        
        # Earnings & Deductions Side by Side
        earnings = payroll_data.get('earnings', {})
        deductions = payroll_data.get('deductions', {})
        
        # Prepare earnings list
        earnings_rows = [['Earnings', 'Amount (₹)']]
        earnings_rows.append(['Basic Salary', f"{earnings.get('basic', 0):,.2f}"])
        earnings_rows.append(['House Rent Allowance (HRA)', f"{earnings.get('hra', 0):,.2f}"])
        earnings_rows.append(['Special Allowance', f"{earnings.get('special_allowance', 0):,.2f}"])
        earnings_rows.append(['Conveyance Allowance', f"{earnings.get('conveyance', 0):,.2f}"])
        earnings_rows.append(['Medical Allowance', f"{earnings.get('medical', 0):,.2f}"])
        earnings_rows.append(['Overtime Pay', f"{earnings.get('overtime_pay', 0):,.2f}"])
        earnings_rows.append(['Other Allowances', f"{earnings.get('other_allowances', 0):,.2f}"])
        earnings_rows.append(['Gross Earnings', f"{earnings.get('gross', 0):,.2f}"])
        
        # Prepare deductions list
        ded_rows = [['Deductions', 'Amount (₹)']]
        ded_rows.append(['Provident Fund (PF)', f"{deductions.get('pf', 0):,.2f}"])
        ded_rows.append(['ESI', f"{deductions.get('esi', 0):,.2f}"])
        ded_rows.append(['Professional Tax (PT)', f"{deductions.get('professional_tax', 0):,.2f}"])
        ded_rows.append(['Income Tax (TDS)', f"{deductions.get('tds', 0):,.2f}"])
        ded_rows.append(['LOP Deduction', f"{deductions.get('lop_deduction', 0):,.2f}"])
        ded_rows.append(['Other Deductions', f"{deductions.get('other', 0):,.2f}"])
        ded_rows.append(['', ''])  # Empty row for alignment
        ded_rows.append(['Total Deductions', f"{deductions.get('total', 0):,.2f}"])
        
        # Create two-column layout
        earn_table = Table(earnings_rows, colWidths=[150, 80])
        earn_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#48bb78')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#c6f6d5')),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
            ('TOPPADDING', (0, 0), (-1, -1), 5),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#9ae6b4')),
        ]))
        
        ded_table = Table(ded_rows, colWidths=[150, 80])
        ded_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f56565')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#fed7d7')),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
            ('TOPPADDING', (0, 0), (-1, -1), 5),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#feb2b2')),
        ]))
        
        # Combine in a single row
        combined = Table([[earn_table, ded_table]], colWidths=[240, 240])
        combined.setStyle(TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        elements.append(combined)
        elements.append(Spacer(1, 15))
        
        # Net Pay Summary
        summary = payroll_data.get('summary', {})
        net_pay = summary.get('net_pay', 0)
        
        net_data = [
            ['Net Pay', f"₹ {net_pay:,.2f}"]
        ]
        net_table = Table(net_data, colWidths=[380, 100])
        net_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#4299e1')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.white),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 12),
            ('ALIGN', (0, 0), (0, 0), 'LEFT'),
            ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
            ('TOPPADDING', (0, 0), (-1, -1), 10),
            ('LEFTPADDING', (0, 0), (0, 0), 10),
            ('RIGHTPADDING', (1, 0), (1, 0), 10),
        ]))
        elements.append(net_table)
        elements.append(Spacer(1, 10))
        
        # Amount in Words
        if NUM2WORDS_AVAILABLE:
            try:
                amount_words = num2words(int(net_pay), lang='en_IN', to='currency')
            except:
                amount_words = self._number_to_words(int(net_pay))
        else:
            amount_words = self._number_to_words(int(net_pay))
        
        elements.append(Paragraph(
            f"<b>Amount in words:</b> {amount_words.title()} Only",
            self.styles['Normal']
        ))
        elements.append(Spacer(1, 15))
        
        # Employer Contributions (for information)
        employer = payroll_data.get('employer_contributions', {})
        if employer:
            elements.append(Paragraph("EMPLOYER CONTRIBUTIONS (For Your Information)", self.styles['SectionHeader']))
            emp_contrib = [
                ['Contribution', 'Amount (₹)'],
                ['Employer PF', f"{employer.get('pf', 0):,.2f}"],
                ['Employer ESI', f"{employer.get('esi', 0):,.2f}"],
                ['Gratuity Provision', f"{employer.get('gratuity', 0):,.2f}"],
                ['Total CTC Components', f"{employer.get('total', 0):,.2f}"],
            ]
            emp_contrib_table = Table(emp_contrib, colWidths=[200, 100])
            emp_contrib_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#805ad5')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
                ('TOPPADDING', (0, 0), (-1, -1), 5),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#b794f4')),
            ]))
            elements.append(emp_contrib_table)
            elements.append(Spacer(1, 15))
        
        # YTD Summary
        ytd = payroll_data.get('ytd', {})
        if ytd:
            elements.append(Paragraph("YEAR-TO-DATE SUMMARY", self.styles['SectionHeader']))
            ytd_data = [
                ['Description', 'Amount (₹)'],
                ['Gross Earnings (YTD)', f"{ytd.get('gross_earnings', 0):,.2f}"],
                ['Total Deductions (YTD)', f"{ytd.get('total_deductions', 0):,.2f}"],
                ['PF Contribution (YTD)', f"{ytd.get('pf_ytd', 0):,.2f}"],
                ['TDS Deducted (YTD)', f"{ytd.get('tds_ytd', 0):,.2f}"],
            ]
            ytd_table = Table(ytd_data, colWidths=[200, 100])
            ytd_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#667eea')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
                ('TOPPADDING', (0, 0), (-1, -1), 5),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#a3bffa')),
            ]))
            elements.append(ytd_table)
        
        # Footer
        elements.append(Spacer(1, 30))
        elements.append(Paragraph(
            "This is a computer-generated payslip and does not require a signature.<br/>"
            "For any queries, please contact HR.",
            self.styles['FooterText']
        ))
        elements.append(Paragraph(
            f"Generated on: {datetime.now().strftime('%d-%b-%Y %H:%M:%S')}",
            self.styles['FooterText']
        ))
        
        # Build PDF
        doc.build(elements)
        buffer.seek(0)
        return buffer.getvalue()
    
    def _number_to_words(self, num: int) -> str:
        """Fallback number to words converter for Indian currency"""
        if num == 0:
            return "Zero Rupees"
            
        ones = ['', 'One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine',
                'Ten', 'Eleven', 'Twelve', 'Thirteen', 'Fourteen', 'Fifteen', 'Sixteen',
                'Seventeen', 'Eighteen', 'Nineteen']
        tens = ['', '', 'Twenty', 'Thirty', 'Forty', 'Fifty', 'Sixty', 'Seventy', 'Eighty', 'Ninety']
        
        def convert_below_thousand(n):
            if n < 20:
                return ones[n]
            elif n < 100:
                return tens[n // 10] + ('' if n % 10 == 0 else ' ' + ones[n % 10])
            else:
                return ones[n // 100] + ' Hundred' + ('' if n % 100 == 0 else ' and ' + convert_below_thousand(n % 100))
        
        if num < 1000:
            return convert_below_thousand(num) + " Rupees"
        elif num < 100000:
            return convert_below_thousand(num // 1000) + ' Thousand' + ('' if num % 1000 == 0 else ' ' + convert_below_thousand(num % 1000)) + " Rupees"
        elif num < 10000000:
            return convert_below_thousand(num // 100000) + ' Lakh' + ('' if num % 100000 == 0 else ' ' + self._number_to_words(num % 100000).replace(" Rupees", "")) + " Rupees"
        else:
            return convert_below_thousand(num // 10000000) + ' Crore' + ('' if num % 10000000 == 0 else ' ' + self._number_to_words(num % 10000000).replace(" Rupees", "")) + " Rupees"


class BankFileExporter:
    """Export bank payment files in various formats"""
    
    NEFT_HEADERS = [
        "Transaction Type", "Beneficiary Code", "Beneficiary Account Number",
        "Transaction Amount", "Beneficiary Name", "Drawee Location",
        "Print Location", "Bene Address 1", "Bene Address 2", "Bene Address 3",
        "Bene Address 4", "IFSC Code", "Email", "Beneficiary Mobile"
    ]
    
    HDFC_HEADERS = [
        "Sr No", "Account Number", "Amount", "Transaction Code", "Client Code",
        "Beneficiary Name", "Bank Name", "IFSC Code", "Debit Account Number",
        "Email ID", "Mobile No"
    ]
    
    async def export_neft_file(self, payroll_results: List[Dict[str, Any]], 
                               company_code: str = "SIMPLIFYHR") -> bytes:
        """Export NEFT payment file for bulk salary transfer"""
        buffer = io.StringIO()
        writer = csv.writer(buffer)
        writer.writerow(self.NEFT_HEADERS)
        
        for i, result in enumerate(payroll_results):
            emp = result.get('employee', {})
            summary = result.get('summary', {})
            banking = emp.get('banking', {})
            
            row = [
                "N",  # NEFT transaction
                f"{company_code}{str(i+1).zfill(5)}",  # Beneficiary code
                banking.get('account_number', ''),
                f"{summary.get('net_pay', 0):.2f}",
                emp.get('name', ''),
                banking.get('bank_city', 'DELHI'),
                banking.get('print_location', 'DELHI'),
                emp.get('address_line1', ''),
                emp.get('address_line2', ''),
                emp.get('city', ''),
                emp.get('pincode', ''),
                banking.get('ifsc_code', ''),
                emp.get('email', ''),
                emp.get('phone', '')
            ]
            writer.writerow(row)
        
        buffer.seek(0)
        return buffer.getvalue().encode('utf-8')
    
    async def export_hdfc_file(self, payroll_results: List[Dict[str, Any]],
                                debit_account: str = "",
                                client_code: str = "SIMPLIFYHR") -> bytes:
        """Export HDFC Bank format payment file"""
        buffer = io.StringIO()
        writer = csv.writer(buffer)
        writer.writerow(self.HDFC_HEADERS)
        
        for i, result in enumerate(payroll_results):
            emp = result.get('employee', {})
            summary = result.get('summary', {})
            banking = emp.get('banking', {})
            
            row = [
                i + 1,  # Serial number
                banking.get('account_number', ''),
                f"{summary.get('net_pay', 0):.2f}",
                "IFT",  # Internal Fund Transfer code
                client_code,
                emp.get('name', ''),
                banking.get('bank_name', ''),
                banking.get('ifsc_code', ''),
                debit_account,
                emp.get('email', ''),
                emp.get('phone', '')
            ]
            writer.writerow(row)
        
        buffer.seek(0)
        return buffer.getvalue().encode('utf-8')
    
    async def export_generic_csv(self, payroll_results: List[Dict[str, Any]]) -> bytes:
        """Export generic CSV file for bank transfers"""
        buffer = io.StringIO()
        writer = csv.writer(buffer)
        
        headers = [
            "Employee ID", "Employee Name", "Department", "Designation",
            "Bank Name", "Account Number", "IFSC Code",
            "Basic", "HRA", "Special Allowance", "Gross Salary",
            "PF", "ESI", "PT", "TDS", "Total Deductions",
            "Net Pay", "Payment Date"
        ]
        writer.writerow(headers)
        
        for result in payroll_results:
            emp = result.get('employee', {})
            earnings = result.get('earnings', {})
            deductions = result.get('deductions', {})
            summary = result.get('summary', {})
            banking = emp.get('banking', {})
            period = result.get('period', {})
            
            row = [
                emp.get('emp_id', ''),
                emp.get('name', ''),
                emp.get('department', ''),
                emp.get('designation', ''),
                banking.get('bank_name', ''),
                banking.get('account_number', ''),
                banking.get('ifsc_code', ''),
                earnings.get('basic', 0),
                earnings.get('hra', 0),
                earnings.get('special_allowance', 0),
                earnings.get('gross', 0),
                deductions.get('pf', 0),
                deductions.get('esi', 0),
                deductions.get('professional_tax', 0),
                deductions.get('tds', 0),
                deductions.get('total', 0),
                summary.get('net_pay', 0),
                f"{period.get('month', '')} {period.get('year', '')}"
            ]
            writer.writerow(row)
        
        buffer.seek(0)
        return buffer.getvalue().encode('utf-8')
    
    async def export_summary_report(self, payroll_results: List[Dict[str, Any]],
                                     department: Optional[str] = None) -> bytes:
        """Export payroll summary report"""
        buffer = io.StringIO()
        writer = csv.writer(buffer)
        
        # Filter by department if specified
        if department:
            payroll_results = [r for r in payroll_results 
                            if r.get('employee', {}).get('department') == department]
        
        # Calculate totals
        total_gross = sum(r.get('earnings', {}).get('gross', 0) for r in payroll_results)
        total_pf = sum(r.get('deductions', {}).get('pf', 0) for r in payroll_results)
        total_esi = sum(r.get('deductions', {}).get('esi', 0) for r in payroll_results)
        total_pt = sum(r.get('deductions', {}).get('professional_tax', 0) for r in payroll_results)
        total_tds = sum(r.get('deductions', {}).get('tds', 0) for r in payroll_results)
        total_deductions = sum(r.get('deductions', {}).get('total', 0) for r in payroll_results)
        total_net = sum(r.get('summary', {}).get('net_pay', 0) for r in payroll_results)
        total_employer_pf = sum(r.get('employer_contributions', {}).get('pf', 0) for r in payroll_results)
        total_employer_esi = sum(r.get('employer_contributions', {}).get('esi', 0) for r in payroll_results)
        
        # Header section
        writer.writerow(["PAYROLL SUMMARY REPORT"])
        writer.writerow([f"Generated: {datetime.now().strftime('%d-%b-%Y %H:%M:%S')}"])
        if department:
            writer.writerow([f"Department: {department}"])
        writer.writerow([f"Total Employees: {len(payroll_results)}"])
        writer.writerow([])
        
        # Summary section
        writer.writerow(["SUMMARY"])
        writer.writerow(["Description", "Amount (₹)"])
        writer.writerow(["Total Gross Salary", f"{total_gross:,.2f}"])
        writer.writerow(["Total PF (Employee)", f"{total_pf:,.2f}"])
        writer.writerow(["Total ESI (Employee)", f"{total_esi:,.2f}"])
        writer.writerow(["Total Professional Tax", f"{total_pt:,.2f}"])
        writer.writerow(["Total TDS", f"{total_tds:,.2f}"])
        writer.writerow(["Total Deductions", f"{total_deductions:,.2f}"])
        writer.writerow(["Total Net Pay", f"{total_net:,.2f}"])
        writer.writerow([])
        writer.writerow(["EMPLOYER CONTRIBUTIONS"])
        writer.writerow(["Employer PF Total", f"{total_employer_pf:,.2f}"])
        writer.writerow(["Employer ESI Total", f"{total_employer_esi:,.2f}"])
        writer.writerow([])
        
        # Department-wise breakdown
        writer.writerow(["DEPARTMENT-WISE BREAKDOWN"])
        writer.writerow(["Department", "Employees", "Gross", "Deductions", "Net Pay"])
        
        departments = {}
        for r in payroll_results:
            dept = r.get('employee', {}).get('department', 'Unknown')
            if dept not in departments:
                departments[dept] = {'count': 0, 'gross': 0, 'deductions': 0, 'net': 0}
            departments[dept]['count'] += 1
            departments[dept]['gross'] += r.get('earnings', {}).get('gross', 0)
            departments[dept]['deductions'] += r.get('deductions', {}).get('total', 0)
            departments[dept]['net'] += r.get('summary', {}).get('net_pay', 0)
        
        for dept, data in sorted(departments.items()):
            writer.writerow([
                dept,
                data['count'],
                f"{data['gross']:,.2f}",
                f"{data['deductions']:,.2f}",
                f"{data['net']:,.2f}"
            ])
        
        writer.writerow([])
        
        # Employee-wise detail
        writer.writerow(["EMPLOYEE-WISE DETAIL"])
        writer.writerow([
            "Employee ID", "Name", "Department", "Gross", "PF", "ESI", "PT", "TDS", "Net Pay"
        ])
        
        for r in payroll_results:
            emp = r.get('employee', {})
            earnings = r.get('earnings', {})
            deductions = r.get('deductions', {})
            summary = r.get('summary', {})
            
            writer.writerow([
                emp.get('emp_id', ''),
                emp.get('name', ''),
                emp.get('department', ''),
                f"{earnings.get('gross', 0):,.2f}",
                f"{deductions.get('pf', 0):,.2f}",
                f"{deductions.get('esi', 0):,.2f}",
                f"{deductions.get('professional_tax', 0):,.2f}",
                f"{deductions.get('tds', 0):,.2f}",
                f"{summary.get('net_pay', 0):,.2f}"
            ])
        
        buffer.seek(0)
        return buffer.getvalue().encode('utf-8')


class StatutoryReportExporter:
    """Export statutory compliance reports (PF, ESI, PT)"""
    
    async def export_pf_ecr(self, payroll_results: List[Dict[str, Any]], 
                            establishment_id: str = "") -> bytes:
        """Export PF ECR (Electronic Challan cum Return) file"""
        lines = []
        lines.append(f"#~#")  # Header marker
        lines.append(establishment_id)
        
        for result in payroll_results:
            emp = result.get('employee', {})
            deductions = result.get('deductions', {})
            employer = result.get('employer_contributions', {})
            earnings = result.get('earnings', {})
            
            # ECR Format
            uan = emp.get('uan', '')
            name = emp.get('name', '')
            gross = earnings.get('gross', 0)
            epf_wages = min(earnings.get('basic', 0), 15000)  # EPF ceiling
            
            line = f"{uan}|{name}|{int(gross)}|{int(epf_wages)}|{int(epf_wages)}|{int(epf_wages)}|"
            line += f"{int(deductions.get('pf', 0))}|{int(employer.get('eps', 0))}|"
            line += f"{int(employer.get('edli', 0))}|0|0|0"
            lines.append(line)
        
        return '\n'.join(lines).encode('utf-8')
    
    async def export_esi_return(self, payroll_results: List[Dict[str, Any]],
                                 employer_code: str = "") -> bytes:
        """Export ESI monthly return file"""
        buffer = io.StringIO()
        writer = csv.writer(buffer)
        
        writer.writerow(["ESI MONTHLY CONTRIBUTION RETURN"])
        writer.writerow([f"Employer Code: {employer_code}"])
        writer.writerow([f"Period: {datetime.now().strftime('%B %Y')}"])
        writer.writerow([])
        
        writer.writerow([
            "IP Number", "Name", "Total Wages", "Days Worked",
            "Employee Share", "Employer Share", "Total Contribution"
        ])
        
        total_employee = 0
        total_employer = 0
        
        for result in payroll_results:
            emp = result.get('employee', {})
            deductions = result.get('deductions', {})
            employer = result.get('employer_contributions', {})
            earnings = result.get('earnings', {})
            attendance = result.get('attendance', {})
            
            # Only include if ESI applicable (gross <= 21000)
            if earnings.get('gross', 0) <= 21000:
                emp_share = deductions.get('esi', 0)
                empr_share = employer.get('esi', 0)
                total_employee += emp_share
                total_employer += empr_share
                
                writer.writerow([
                    emp.get('esi_number', ''),
                    emp.get('name', ''),
                    f"{earnings.get('gross', 0):,.2f}",
                    attendance.get('days_worked', 0),
                    f"{emp_share:,.2f}",
                    f"{empr_share:,.2f}",
                    f"{emp_share + empr_share:,.2f}"
                ])
        
        writer.writerow([])
        writer.writerow(["TOTALS", "", "", "", 
                        f"{total_employee:,.2f}", 
                        f"{total_employer:,.2f}",
                        f"{total_employee + total_employer:,.2f}"])
        
        buffer.seek(0)
        return buffer.getvalue().encode('utf-8')
    
    async def export_pt_return(self, payroll_results: List[Dict[str, Any]],
                                state: str = "Maharashtra") -> bytes:
        """Export Professional Tax return file"""
        buffer = io.StringIO()
        writer = csv.writer(buffer)
        
        writer.writerow(["PROFESSIONAL TAX RETURN"])
        writer.writerow([f"State: {state}"])
        writer.writerow([f"Period: {datetime.now().strftime('%B %Y')}"])
        writer.writerow([])
        
        writer.writerow([
            "Employee ID", "Name", "Gross Salary", "PT Amount"
        ])
        
        total_pt = 0
        
        for result in payroll_results:
            emp = result.get('employee', {})
            deductions = result.get('deductions', {})
            earnings = result.get('earnings', {})
            
            pt = deductions.get('professional_tax', 0)
            if pt > 0:
                total_pt += pt
                writer.writerow([
                    emp.get('emp_id', ''),
                    emp.get('name', ''),
                    f"{earnings.get('gross', 0):,.2f}",
                    f"{pt:,.2f}"
                ])
        
        writer.writerow([])
        writer.writerow(["TOTAL PT PAYABLE", "", "", f"{total_pt:,.2f}"])
        
        buffer.seek(0)
        return buffer.getvalue().encode('utf-8')


# Singleton instances
payslip_generator = PayslipGenerator()
bank_exporter = BankFileExporter()
statutory_exporter = StatutoryReportExporter()
