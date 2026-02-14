"""
Email Service for Sending Payslips
Supports SMTP email with PDF payslip attachments
"""

import os
import smtplib
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
from typing import Optional, Dict, Any, List
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)


class EmailService:
    """Email service for sending payslips to employees"""
    
    def __init__(self):
        self.smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", "587"))
        self.smtp_user = os.getenv("SMTP_USER", "")
        self.smtp_password = os.getenv("SMTP_PASSWORD", "")  # App password for Gmail
        self.from_email = os.getenv("FROM_EMAIL", self.smtp_user)
        self.from_name = os.getenv("FROM_NAME", "Simplify Payroll")
        self.company_name = os.getenv("COMPANY_NAME", "Simplify Payroll")
        
    def is_configured(self) -> bool:
        """Check if email service is properly configured"""
        return bool(self.smtp_user and self.smtp_password)
    
    def _create_payslip_email_body(self, employee_data: Dict[str, Any], payroll_data: Dict[str, Any]) -> str:
        """Create HTML email body for payslip"""
        
        month_year = payroll_data.get('month_year', datetime.now().strftime('%B %Y'))
        employee_name = employee_data.get('name', 'Employee')
        
        # Earnings breakdown
        basic = payroll_data.get('basic_salary', 0)
        hra = payroll_data.get('hra', 0)
        special_allowance = payroll_data.get('special_allowance', 0)
        other_allowances = payroll_data.get('other_allowances', 0)
        gross_salary = payroll_data.get('gross_salary', 0)
        
        # Deductions
        pf_employee = payroll_data.get('pf_employee', 0)
        esi_employee = payroll_data.get('esi_employee', 0)
        professional_tax = payroll_data.get('professional_tax', 0)
        tds = payroll_data.get('tds', 0)
        lop_deduction = payroll_data.get('lop_deduction', 0)
        total_deductions = payroll_data.get('total_deductions', 0)
        
        net_salary = payroll_data.get('net_salary', 0)
        days_worked = payroll_data.get('days_worked', 0)
        total_days = payroll_data.get('total_working_days', 0)
        
        html = f"""
<!DOCTYPE html>
<html>
<head>
    <style>
        body {{ font-family: 'Segoe UI', Arial, sans-serif; line-height: 1.6; color: #333; }}
        .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
        .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
        .header h1 {{ margin: 0; font-size: 24px; }}
        .header p {{ margin: 10px 0 0 0; opacity: 0.9; }}
        .content {{ background: #fff; padding: 30px; border: 1px solid #e0e0e0; }}
        .greeting {{ font-size: 18px; margin-bottom: 20px; }}
        .summary-box {{ background: #f8f9fa; padding: 20px; border-radius: 8px; margin: 20px 0; }}
        .summary-box h3 {{ margin: 0 0 15px 0; color: #667eea; }}
        .salary-table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
        .salary-table th, .salary-table td {{ padding: 12px; text-align: left; border-bottom: 1px solid #e0e0e0; }}
        .salary-table th {{ background: #f8f9fa; font-weight: 600; }}
        .salary-table .amount {{ text-align: right; font-family: 'Courier New', monospace; }}
        .earnings {{ color: #28a745; }}
        .deductions {{ color: #dc3545; }}
        .net-pay {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; }}
        .net-pay td {{ font-size: 18px; font-weight: bold; padding: 15px 12px; }}
        .footer {{ background: #f8f9fa; padding: 20px; text-align: center; font-size: 12px; color: #666; border-radius: 0 0 10px 10px; }}
        .attendance {{ display: inline-block; background: #e3f2fd; padding: 8px 15px; border-radius: 20px; margin: 10px 0; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🏢 {self.company_name}</h1>
            <p>Payslip for {month_year}</p>
        </div>
        
        <div class="content">
            <p class="greeting">Dear <strong>{employee_name}</strong>,</p>
            
            <p>Please find below your salary details for <strong>{month_year}</strong>.</p>
            
            <div class="summary-box">
                <h3>📊 Quick Summary</h3>
                <p><span class="attendance">📅 Days Worked: {days_worked} / {total_days}</span></p>
                <p><strong>Gross Salary:</strong> ₹{gross_salary:,.2f}</p>
                <p><strong>Total Deductions:</strong> ₹{total_deductions:,.2f}</p>
                <p style="font-size: 20px; color: #667eea;"><strong>Net Pay: ₹{net_salary:,.2f}</strong></p>
            </div>
            
            <table class="salary-table">
                <tr>
                    <th colspan="2">💰 Earnings</th>
                </tr>
                <tr>
                    <td>Basic Salary</td>
                    <td class="amount earnings">₹{basic:,.2f}</td>
                </tr>
                <tr>
                    <td>House Rent Allowance (HRA)</td>
                    <td class="amount earnings">₹{hra:,.2f}</td>
                </tr>
                <tr>
                    <td>Special Allowance</td>
                    <td class="amount earnings">₹{special_allowance:,.2f}</td>
                </tr>
                {"<tr><td>Other Allowances</td><td class='amount earnings'>₹{:,.2f}</td></tr>".format(other_allowances) if other_allowances > 0 else ""}
                <tr style="background: #e8f5e9;">
                    <td><strong>Total Earnings</strong></td>
                    <td class="amount earnings"><strong>₹{gross_salary:,.2f}</strong></td>
                </tr>
            </table>
            
            <table class="salary-table">
                <tr>
                    <th colspan="2">📉 Deductions</th>
                </tr>
                {"<tr><td>Provident Fund (PF)</td><td class='amount deductions'>₹{:,.2f}</td></tr>".format(pf_employee) if pf_employee > 0 else ""}
                {"<tr><td>ESI</td><td class='amount deductions'>₹{:,.2f}</td></tr>".format(esi_employee) if esi_employee > 0 else ""}
                {"<tr><td>Professional Tax</td><td class='amount deductions'>₹{:,.2f}</td></tr>".format(professional_tax) if professional_tax > 0 else ""}
                {"<tr><td>TDS / Income Tax</td><td class='amount deductions'>₹{:,.2f}</td></tr>".format(tds) if tds > 0 else ""}
                {"<tr><td>Loss of Pay (LOP)</td><td class='amount deductions'>₹{:,.2f}</td></tr>".format(lop_deduction) if lop_deduction > 0 else ""}
                <tr style="background: #ffebee;">
                    <td><strong>Total Deductions</strong></td>
                    <td class="amount deductions"><strong>₹{total_deductions:,.2f}</strong></td>
                </tr>
            </table>
            
            <table class="salary-table">
                <tr class="net-pay">
                    <td>💵 Net Pay (Take Home)</td>
                    <td class="amount">₹{net_salary:,.2f}</td>
                </tr>
            </table>
            
            <p style="margin-top: 30px;">If you have any questions regarding your payslip, please contact the HR department.</p>
            
            <p>Best regards,<br><strong>{self.company_name} HR Team</strong></p>
        </div>
        
        <div class="footer">
            <p>This is a system-generated email. Please do not reply to this email.</p>
            <p>© {datetime.now().year} {self.company_name}. All rights reserved.</p>
        </div>
    </div>
</body>
</html>
"""
        return html
    
    def _create_plain_text_body(self, employee_data: Dict[str, Any], payroll_data: Dict[str, Any]) -> str:
        """Create plain text email body as fallback"""
        
        month_year = payroll_data.get('month_year', datetime.now().strftime('%B %Y'))
        employee_name = employee_data.get('name', 'Employee')
        
        text = f"""
{self.company_name}
Payslip for {month_year}
{'=' * 50}

Dear {employee_name},

Please find below your salary details for {month_year}.

EARNINGS:
---------
Basic Salary:        ₹{payroll_data.get('basic_salary', 0):,.2f}
HRA:                 ₹{payroll_data.get('hra', 0):,.2f}
Special Allowance:   ₹{payroll_data.get('special_allowance', 0):,.2f}
Other Allowances:    ₹{payroll_data.get('other_allowances', 0):,.2f}
---------
Gross Salary:        ₹{payroll_data.get('gross_salary', 0):,.2f}

DEDUCTIONS:
---------
Provident Fund:      ₹{payroll_data.get('pf_employee', 0):,.2f}
ESI:                 ₹{payroll_data.get('esi_employee', 0):,.2f}
Professional Tax:    ₹{payroll_data.get('professional_tax', 0):,.2f}
TDS:                 ₹{payroll_data.get('tds', 0):,.2f}
LOP Deduction:       ₹{payroll_data.get('lop_deduction', 0):,.2f}
---------
Total Deductions:    ₹{payroll_data.get('total_deductions', 0):,.2f}

{'=' * 50}
NET PAY:             ₹{payroll_data.get('net_salary', 0):,.2f}
{'=' * 50}

Days Worked: {payroll_data.get('days_worked', 0)} / {payroll_data.get('total_working_days', 0)}

Best regards,
{self.company_name} HR Team

This is a system-generated email. Please do not reply.
"""
        return text
    
    async def send_payslip_email(
        self,
        employee_email: str,
        employee_data: Dict[str, Any],
        payroll_data: Dict[str, Any],
        pdf_attachment: Optional[bytes] = None
    ) -> Dict[str, Any]:
        """
        Send payslip email to employee
        
        Args:
            employee_email: Employee's email address
            employee_data: Dict with employee info (name, employee_code, etc.)
            payroll_data: Dict with payroll calculation results
            pdf_attachment: Optional PDF payslip as bytes
            
        Returns:
            Dict with success status and message
        """
        if not self.is_configured():
            logger.error("Email service not configured. Set SMTP_USER and SMTP_PASSWORD in .env")
            return {
                "success": False,
                "error": "Email service not configured",
                "email": employee_email
            }
        
        try:
            month_year = payroll_data.get('month_year', datetime.now().strftime('%B %Y'))
            employee_name = employee_data.get('name', 'Employee')
            
            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = f"🧾 Payslip for {month_year} - {self.company_name}"
            msg['From'] = f"{self.from_name} <{self.from_email}>"
            msg['To'] = employee_email
            
            # Attach plain text and HTML versions
            plain_text = self._create_plain_text_body(employee_data, payroll_data)
            html_body = self._create_payslip_email_body(employee_data, payroll_data)
            
            msg.attach(MIMEText(plain_text, 'plain'))
            msg.attach(MIMEText(html_body, 'html'))
            
            # Attach PDF if provided
            if pdf_attachment:
                pdf_part = MIMEApplication(pdf_attachment, Name=f"Payslip_{month_year.replace(' ', '_')}_{employee_name}.pdf")
                pdf_part['Content-Disposition'] = f'attachment; filename="Payslip_{month_year.replace(" ", "_")}_{employee_name}.pdf"'
                msg.attach(pdf_part)
            
            # Send email
            logger.info(f"📧 Sending payslip to {employee_email}...")
            
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_user, self.smtp_password)
                server.send_message(msg)
            
            logger.info(f"✅ Payslip sent successfully to {employee_email}")
            
            return {
                "success": True,
                "message": f"Payslip sent to {employee_email}",
                "email": employee_email,
                "employee_name": employee_name
            }
            
        except smtplib.SMTPAuthenticationError as e:
            logger.error(f"❌ SMTP Authentication failed: {e}")
            return {
                "success": False,
                "error": "Email authentication failed. Check SMTP credentials.",
                "email": employee_email
            }
        except smtplib.SMTPException as e:
            logger.error(f"❌ SMTP Error: {e}")
            return {
                "success": False,
                "error": f"SMTP error: {str(e)}",
                "email": employee_email
            }
        except Exception as e:
            logger.error(f"❌ Error sending email to {employee_email}: {e}")
            return {
                "success": False,
                "error": str(e),
                "email": employee_email
            }
    
    async def send_bulk_payslips(
        self,
        payroll_results: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Send payslip emails to multiple employees
        
        Args:
            payroll_results: List of dicts containing employee_data, payroll_data, and email
            
        Returns:
            Summary of email sending results
        """
        results = {
            "total": len(payroll_results),
            "sent": 0,
            "failed": 0,
            "details": []
        }
        
        for item in payroll_results:
            employee_email = item.get('email')
            employee_data = item.get('employee_data', {})
            payroll_data = item.get('payroll_data', {})
            pdf_attachment = item.get('pdf', None)
            
            if not employee_email:
                results['failed'] += 1
                results['details'].append({
                    "success": False,
                    "error": "No email address provided",
                    "employee_name": employee_data.get('name', 'Unknown')
                })
                continue
            
            result = await self.send_payslip_email(
                employee_email=employee_email,
                employee_data=employee_data,
                payroll_data=payroll_data,
                pdf_attachment=pdf_attachment
            )
            
            if result['success']:
                results['sent'] += 1
            else:
                results['failed'] += 1
            
            results['details'].append(result)
        
        logger.info(f"📊 Bulk email summary: {results['sent']}/{results['total']} sent successfully")
        
        return results


# Singleton instance
email_service = EmailService()


def get_email_service() -> EmailService:
    """Get email service instance"""
    return email_service
