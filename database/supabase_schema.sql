-- ============================================================
-- SIMPLIFY PAYROLL - SUPABASE DATABASE SCHEMA
-- Indian Payroll System with PF, ESI, PT, TDS Compliance
-- ============================================================

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ============================================================
-- 1. COMPANY SETTINGS TABLE
-- ============================================================
CREATE TABLE IF NOT EXISTS company_settings (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    company_name VARCHAR(255) NOT NULL,
    company_address TEXT,
    company_pan VARCHAR(10),
    company_tan VARCHAR(10),
    pf_establishment_code VARCHAR(50),
    esi_establishment_code VARCHAR(50),
    pt_registration_no VARCHAR(50),
    
    -- PF Settings
    pf_employer_rate DECIMAL(5,2) DEFAULT 12.00,
    pf_employee_rate DECIMAL(5,2) DEFAULT 12.00,
    pf_admin_charges DECIMAL(5,2) DEFAULT 0.50,
    pf_edli_charges DECIMAL(5,2) DEFAULT 0.50,
    pf_wage_ceiling DECIMAL(12,2) DEFAULT 15000.00,
    
    -- ESI Settings
    esi_employer_rate DECIMAL(5,2) DEFAULT 3.25,
    esi_employee_rate DECIMAL(5,2) DEFAULT 0.75,
    esi_wage_ceiling DECIMAL(12,2) DEFAULT 21000.00,
    
    -- Gratuity Settings
    gratuity_rate DECIMAL(5,2) DEFAULT 4.81,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ============================================================
-- 2. DESIGNATIONS TABLE
-- ============================================================
CREATE TABLE IF NOT EXISTS designations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(100) NOT NULL UNIQUE,
    band VARCHAR(20),
    description TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ============================================================
-- 3. LOCATIONS TABLE
-- ============================================================
CREATE TABLE IF NOT EXISTS locations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(100) NOT NULL,
    state VARCHAR(100) NOT NULL,
    pt_applicable BOOLEAN DEFAULT TRUE,
    pt_amount DECIMAL(10,2) DEFAULT 200.00,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ============================================================
-- 4. EMPLOYEES TABLE (Main Employee Master)
-- ============================================================
CREATE TABLE IF NOT EXISTS employees (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    
    -- Basic Information
    employee_id VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    father_name VARCHAR(255),
    mother_name VARCHAR(255),
    spouse_name VARCHAR(255),
    
    -- Employment Details
    joining_date DATE NOT NULL,
    release_date DATE,
    designation_id UUID REFERENCES designations(id),
    band VARCHAR(20),
    reporting_manager_id UUID REFERENCES employees(id),
    
    -- Location
    location_id UUID REFERENCES locations(id),
    state VARCHAR(100),
    address TEXT,
    
    -- Contact Information
    mobile_no VARCHAR(15),
    emergency_contact_no VARCHAR(15),
    email_official VARCHAR(255),
    email_personal VARCHAR(255),
    
    -- Statutory IDs
    pan_no VARCHAR(10),
    uan VARCHAR(20),
    esi_number VARCHAR(20),
    
    -- Assets
    laptop_serial_no VARCHAR(100),
    
    -- Package Information
    package_yearly DECIMAL(15,2),
    package_monthly DECIMAL(15,2),
    
    -- Bank Details
    bank_name VARCHAR(100),
    bank_account_no VARCHAR(30),
    bank_ifsc VARCHAR(15),
    
    -- Auth Link (links to Supabase auth.users)
    auth_user_id UUID REFERENCES auth.users(id),
    
    -- Status
    is_active BOOLEAN DEFAULT TRUE,
    remarks TEXT,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create index for faster lookups
CREATE INDEX idx_employees_employee_id ON employees(employee_id);
CREATE INDEX idx_employees_is_active ON employees(is_active);

-- ============================================================
-- 5. SALARY STRUCTURE TABLE (Monthly Salary Components)
-- ============================================================
CREATE TABLE IF NOT EXISTS salary_structures (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    employee_id UUID NOT NULL REFERENCES employees(id) ON DELETE CASCADE,
    
    -- Effective Period
    effective_from DATE NOT NULL,
    effective_to DATE,
    
    -- Earnings
    basic DECIMAL(12,2) NOT NULL DEFAULT 0,
    hra DECIMAL(12,2) DEFAULT 0,
    special_allowance DECIMAL(12,2) DEFAULT 0,
    
    -- Gross
    gross_salary DECIMAL(12,2) GENERATED ALWAYS AS (basic + hra + special_allowance) STORED,
    
    -- Deductions (Employee Contribution)
    epf_employee DECIMAL(12,2) DEFAULT 0,
    esi_employee DECIMAL(12,2) DEFAULT 0,
    
    -- Employer Contributions
    pf_company DECIMAL(12,2) DEFAULT 0,
    pension_company DECIMAL(12,2) DEFAULT 0,
    esi_company DECIMAL(12,2) DEFAULT 0,
    gratuity DECIMAL(12,2) DEFAULT 0,
    
    -- CTC
    ctc DECIMAL(12,2) DEFAULT 0,
    
    is_current BOOLEAN DEFAULT TRUE,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    UNIQUE(employee_id, effective_from)
);

-- ============================================================
-- 6. TAX DECLARATIONS TABLE (Employee Tax Saving Declarations)
-- ============================================================
CREATE TABLE IF NOT EXISTS tax_declarations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    employee_id UUID NOT NULL REFERENCES employees(id) ON DELETE CASCADE,
    financial_year VARCHAR(10) NOT NULL, -- e.g., '2024-25'
    
    -- Tax Regime
    tax_regime VARCHAR(10) DEFAULT 'NEW' CHECK (tax_regime IN ('OLD', 'NEW')),
    
    -- Other Income
    income_from_other_source DECIMAL(12,2) DEFAULT 0,
    salary_from_other_employer DECIMAL(12,2) DEFAULT 0,
    income_from_house_property DECIMAL(12,2) DEFAULT 0,
    interest_paid_on_loan DECIMAL(12,2) DEFAULT 0,
    
    -- Rent Details (for HRA exemption)
    rent_paid DECIMAL(12,2) DEFAULT 0,
    landlord_pan VARCHAR(10),
    landlord_name VARCHAR(255),
    landlord_address TEXT,
    
    -- Section 80C (Max 1.5L)
    section_80c_amount DECIMAL(12,2) DEFAULT 0,
    
    -- Section 80D (Medical Insurance)
    section_80d_self_family DECIMAL(12,2) DEFAULT 0,
    section_80d_parents DECIMAL(12,2) DEFAULT 0,
    section_80d_parents_senior BOOLEAN DEFAULT FALSE,
    
    -- Section 80E (Education Loan Interest)
    section_80e_interest DECIMAL(12,2) DEFAULT 0,
    section_80e_years_claimed INTEGER DEFAULT 0,
    
    -- Section 80G (Donations)
    section_80g_donation_amount DECIMAL(12,2) DEFAULT 0,
    section_80g_donation_type VARCHAR(50),
    
    -- Section 80TTA/80TTB (Savings Interest)
    section_80tta_80ttb_interest DECIMAL(12,2) DEFAULT 0,
    section_80tta_80ttb_type VARCHAR(10) CHECK (section_80tta_80ttb_type IN ('80TTA', '80TTB')),
    
    -- Section 80CCD(1B) - NPS
    section_80ccd_1b_nps DECIMAL(12,2) DEFAULT 0,
    
    -- Calculated Fields
    total_income DECIMAL(15,2) DEFAULT 0,
    hra_exemption DECIMAL(12,2) DEFAULT 0,
    standard_deduction DECIMAL(12,2) DEFAULT 50000,
    total_deductions DECIMAL(15,2) DEFAULT 0,
    taxable_income DECIMAL(15,2) DEFAULT 0,
    tax_payable_annual DECIMAL(12,2) DEFAULT 0,
    
    -- Status
    status VARCHAR(20) DEFAULT 'DRAFT' CHECK (status IN ('DRAFT', 'SUBMITTED', 'VERIFIED', 'LOCKED')),
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    UNIQUE(employee_id, financial_year)
);

-- ============================================================
-- 7. PAY PERIODS TABLE
-- ============================================================
CREATE TABLE IF NOT EXISTS pay_periods (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    period_name VARCHAR(50) NOT NULL, -- e.g., 'January 2025'
    period_year INTEGER NOT NULL,
    period_month INTEGER NOT NULL CHECK (period_month >= 1 AND period_month <= 12),
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    total_days INTEGER NOT NULL,
    working_days INTEGER,
    status VARCHAR(20) DEFAULT 'OPEN' CHECK (status IN ('OPEN', 'PROCESSING', 'CLOSED', 'LOCKED')),
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    UNIQUE(period_year, period_month)
);

-- ============================================================
-- 8. PAYROLL RUNS TABLE
-- ============================================================
CREATE TABLE IF NOT EXISTS payroll_runs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    pay_period_id UUID NOT NULL REFERENCES pay_periods(id),
    run_date TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    run_by UUID REFERENCES auth.users(id),
    
    total_employees INTEGER DEFAULT 0,
    total_gross DECIMAL(15,2) DEFAULT 0,
    total_deductions DECIMAL(15,2) DEFAULT 0,
    total_net_pay DECIMAL(15,2) DEFAULT 0,
    
    status VARCHAR(20) DEFAULT 'DRAFT' CHECK (status IN ('DRAFT', 'CALCULATED', 'APPROVED', 'PAID', 'CANCELLED')),
    approved_by UUID REFERENCES auth.users(id),
    approved_at TIMESTAMP WITH TIME ZONE,
    
    remarks TEXT,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ============================================================
-- 9. PAYSLIPS TABLE (Monthly Payslip for each employee)
-- ============================================================
CREATE TABLE IF NOT EXISTS payslips (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    payroll_run_id UUID NOT NULL REFERENCES payroll_runs(id) ON DELETE CASCADE,
    employee_id UUID NOT NULL REFERENCES employees(id),
    pay_period_id UUID NOT NULL REFERENCES pay_periods(id),
    
    -- Days Information
    days_in_month INTEGER NOT NULL,
    payable_days DECIMAL(5,2) NOT NULL,
    lop_days DECIMAL(5,2) DEFAULT 0,
    
    -- Earnings
    basic DECIMAL(12,2) DEFAULT 0,
    hra DECIMAL(12,2) DEFAULT 0,
    special_allowance DECIMAL(12,2) DEFAULT 0,
    other_earnings DECIMAL(12,2) DEFAULT 0,
    joining_bonus DECIMAL(12,2) DEFAULT 0,
    performance_bonus DECIMAL(12,2) DEFAULT 0,
    
    gross_earnings DECIMAL(12,2) DEFAULT 0,
    
    -- Employee Deductions
    epf_employee DECIMAL(12,2) DEFAULT 0,
    esi_employee DECIMAL(12,2) DEFAULT 0,
    professional_tax DECIMAL(12,2) DEFAULT 0,
    tds DECIMAL(12,2) DEFAULT 0,
    other_deductions DECIMAL(12,2) DEFAULT 0,
    
    total_deductions DECIMAL(12,2) DEFAULT 0,
    
    -- Net Salary
    net_salary DECIMAL(12,2) DEFAULT 0,
    
    -- Employer Contributions (Cost to Company breakdown)
    pf_company DECIMAL(12,2) DEFAULT 0,
    pension_company DECIMAL(12,2) DEFAULT 0,
    esi_company DECIMAL(12,2) DEFAULT 0,
    gratuity DECIMAL(12,2) DEFAULT 0,
    
    -- TDS Tracking
    tds_deducted_so_far DECIMAL(12,2) DEFAULT 0,
    remaining_tax DECIMAL(12,2) DEFAULT 0,
    
    -- Status
    status VARCHAR(20) DEFAULT 'DRAFT' CHECK (status IN ('DRAFT', 'CALCULATED', 'APPROVED', 'PAID')),
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    UNIQUE(payroll_run_id, employee_id)
);

-- Create indexes
CREATE INDEX idx_payslips_employee_id ON payslips(employee_id);
CREATE INDEX idx_payslips_pay_period_id ON payslips(pay_period_id);

-- ============================================================
-- 10. ATTENDANCE TABLE (Monthly Attendance Summary)
-- ============================================================
CREATE TABLE IF NOT EXISTS attendance (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    employee_id UUID NOT NULL REFERENCES employees(id) ON DELETE CASCADE,
    pay_period_id UUID NOT NULL REFERENCES pay_periods(id),
    
    total_days INTEGER NOT NULL,
    present_days DECIMAL(5,2) DEFAULT 0,
    leave_days DECIMAL(5,2) DEFAULT 0,
    lop_days DECIMAL(5,2) DEFAULT 0,
    holidays INTEGER DEFAULT 0,
    weekly_offs INTEGER DEFAULT 0,
    
    payable_days DECIMAL(5,2) GENERATED ALWAYS AS (total_days - lop_days) STORED,
    
    remarks TEXT,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    UNIQUE(employee_id, pay_period_id)
);

-- ============================================================
-- 11. BONUS TABLE
-- ============================================================
CREATE TABLE IF NOT EXISTS employee_bonuses (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    employee_id UUID NOT NULL REFERENCES employees(id) ON DELETE CASCADE,
    
    bonus_type VARCHAR(50) NOT NULL CHECK (bonus_type IN ('JOINING', 'PERFORMANCE', 'RETENTION', 'FESTIVAL', 'OTHER')),
    amount DECIMAL(12,2) NOT NULL,
    bonus_date DATE NOT NULL,
    pay_period_id UUID REFERENCES pay_periods(id),
    
    remarks TEXT,
    status VARCHAR(20) DEFAULT 'PENDING' CHECK (status IN ('PENDING', 'APPROVED', 'PAID', 'CANCELLED')),
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ============================================================
-- 12. TAX SLABS TABLE (Income Tax Slabs)
-- ============================================================
CREATE TABLE IF NOT EXISTS tax_slabs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    financial_year VARCHAR(10) NOT NULL,
    tax_regime VARCHAR(10) NOT NULL CHECK (tax_regime IN ('OLD', 'NEW')),
    
    min_income DECIMAL(15,2) NOT NULL,
    max_income DECIMAL(15,2),
    tax_rate DECIMAL(5,2) NOT NULL,
    
    is_active BOOLEAN DEFAULT TRUE,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Insert New Tax Regime Slabs (FY 2024-25)
INSERT INTO tax_slabs (financial_year, tax_regime, min_income, max_income, tax_rate) VALUES
('2024-25', 'NEW', 0, 300000, 0),
('2024-25', 'NEW', 300001, 700000, 5),
('2024-25', 'NEW', 700001, 1000000, 10),
('2024-25', 'NEW', 1000001, 1200000, 15),
('2024-25', 'NEW', 1200001, 1500000, 20),
('2024-25', 'NEW', 1500001, NULL, 30);

-- Insert Old Tax Regime Slabs (FY 2024-25)
INSERT INTO tax_slabs (financial_year, tax_regime, min_income, max_income, tax_rate) VALUES
('2024-25', 'OLD', 0, 250000, 0),
('2024-25', 'OLD', 250001, 500000, 5),
('2024-25', 'OLD', 500001, 1000000, 20),
('2024-25', 'OLD', 1000001, NULL, 30);

-- ============================================================
-- 13. PROFESSIONAL TAX SLABS (State-wise)
-- ============================================================
CREATE TABLE IF NOT EXISTS professional_tax_slabs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    state VARCHAR(100) NOT NULL,
    min_salary DECIMAL(12,2) NOT NULL,
    max_salary DECIMAL(12,2),
    pt_amount DECIMAL(10,2) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Insert sample PT slabs for common states
INSERT INTO professional_tax_slabs (state, min_salary, max_salary, pt_amount) VALUES
('Karnataka', 0, 15000, 0),
('Karnataka', 15001, NULL, 200),
('Maharashtra', 0, 7500, 0),
('Maharashtra', 7501, 10000, 175),
('Maharashtra', 10001, NULL, 200),
('Delhi', 0, NULL, 0),
('Tamil Nadu', 0, 21000, 0),
('Tamil Nadu', 21001, NULL, 208);

-- ============================================================
-- 14. USER ROLES TABLE (For Authorization)
-- ============================================================
CREATE TABLE IF NOT EXISTS user_roles (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    role VARCHAR(50) NOT NULL CHECK (role IN ('SUPER_ADMIN', 'HR_ADMIN', 'PAYROLL_MANAGER', 'FINANCE', 'EMPLOYEE')),
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    UNIQUE(user_id, role)
);

-- ============================================================
-- 15. AUDIT LOGS TABLE
-- ============================================================
CREATE TABLE IF NOT EXISTS audit_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    table_name VARCHAR(100) NOT NULL,
    record_id UUID NOT NULL,
    action VARCHAR(20) NOT NULL CHECK (action IN ('INSERT', 'UPDATE', 'DELETE')),
    old_values JSONB,
    new_values JSONB,
    changed_by UUID REFERENCES auth.users(id),
    changed_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_audit_logs_table_record ON audit_logs(table_name, record_id);

-- ============================================================
-- 16. ROW LEVEL SECURITY (RLS) POLICIES
-- ============================================================

-- Enable RLS on all tables
ALTER TABLE employees ENABLE ROW LEVEL SECURITY;
ALTER TABLE salary_structures ENABLE ROW LEVEL SECURITY;
ALTER TABLE tax_declarations ENABLE ROW LEVEL SECURITY;
ALTER TABLE payslips ENABLE ROW LEVEL SECURITY;
ALTER TABLE payroll_runs ENABLE ROW LEVEL SECURITY;
ALTER TABLE attendance ENABLE ROW LEVEL SECURITY;

-- Helper function to check user role
CREATE OR REPLACE FUNCTION has_role(required_role TEXT)
RETURNS BOOLEAN AS $$
BEGIN
    RETURN EXISTS (
        SELECT 1 FROM user_roles 
        WHERE user_id = auth.uid() 
        AND role = required_role
    );
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Helper function to check if user is admin
CREATE OR REPLACE FUNCTION is_admin()
RETURNS BOOLEAN AS $$
BEGIN
    RETURN EXISTS (
        SELECT 1 FROM user_roles 
        WHERE user_id = auth.uid() 
        AND role IN ('SUPER_ADMIN', 'HR_ADMIN', 'PAYROLL_MANAGER')
    );
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Employees: Admins can see all, employees can see only themselves
CREATE POLICY "Admins can view all employees" ON employees
    FOR SELECT USING (is_admin());

CREATE POLICY "Employees can view own record" ON employees
    FOR SELECT USING (auth_user_id = auth.uid());

CREATE POLICY "Admins can insert employees" ON employees
    FOR INSERT WITH CHECK (is_admin());

CREATE POLICY "Admins can update employees" ON employees
    FOR UPDATE USING (is_admin());

-- Payslips: Admins can see all, employees can see only their own
CREATE POLICY "Admins can view all payslips" ON payslips
    FOR SELECT USING (is_admin());

CREATE POLICY "Employees can view own payslips" ON payslips
    FOR SELECT USING (
        employee_id IN (SELECT id FROM employees WHERE auth_user_id = auth.uid())
    );

CREATE POLICY "Admins can manage payslips" ON payslips
    FOR ALL USING (is_admin());

-- Tax Declarations: Employees can manage their own, admins can view all
CREATE POLICY "Employees can manage own tax declarations" ON tax_declarations
    FOR ALL USING (
        employee_id IN (SELECT id FROM employees WHERE auth_user_id = auth.uid())
    );

CREATE POLICY "Admins can view all tax declarations" ON tax_declarations
    FOR SELECT USING (is_admin());

-- ============================================================
-- 17. USEFUL FUNCTIONS FOR PAYROLL CALCULATION
-- ============================================================

-- Function to calculate HRA exemption
CREATE OR REPLACE FUNCTION calculate_hra_exemption(
    p_basic DECIMAL,
    p_hra_received DECIMAL,
    p_rent_paid DECIMAL,
    p_is_metro BOOLEAN DEFAULT FALSE
)
RETURNS DECIMAL AS $$
DECLARE
    v_hra_percent DECIMAL;
    v_exemption_1 DECIMAL;
    v_exemption_2 DECIMAL;
    v_exemption_3 DECIMAL;
BEGIN
    -- HRA percentage based on city
    v_hra_percent := CASE WHEN p_is_metro THEN 0.50 ELSE 0.40 END;
    
    -- Three conditions for HRA exemption
    v_exemption_1 := p_hra_received;
    v_exemption_2 := p_basic * v_hra_percent;
    v_exemption_3 := GREATEST(p_rent_paid - (p_basic * 0.10), 0);
    
    -- Return minimum of three
    RETURN LEAST(v_exemption_1, v_exemption_2, v_exemption_3);
END;
$$ LANGUAGE plpgsql;

-- Function to calculate income tax
CREATE OR REPLACE FUNCTION calculate_income_tax(
    p_taxable_income DECIMAL,
    p_tax_regime VARCHAR DEFAULT 'NEW',
    p_financial_year VARCHAR DEFAULT '2024-25'
)
RETURNS DECIMAL AS $$
DECLARE
    v_tax DECIMAL := 0;
    v_remaining_income DECIMAL := p_taxable_income;
    v_slab RECORD;
BEGIN
    FOR v_slab IN (
        SELECT min_income, COALESCE(max_income, 999999999) as max_income, tax_rate
        FROM tax_slabs
        WHERE tax_regime = p_tax_regime 
        AND financial_year = p_financial_year
        AND is_active = TRUE
        ORDER BY min_income
    ) LOOP
        IF v_remaining_income <= 0 THEN
            EXIT;
        END IF;
        
        IF p_taxable_income > v_slab.min_income THEN
            DECLARE
                v_taxable_in_slab DECIMAL;
            BEGIN
                v_taxable_in_slab := LEAST(p_taxable_income, v_slab.max_income) - v_slab.min_income;
                v_tax := v_tax + (v_taxable_in_slab * v_slab.tax_rate / 100);
            END;
        END IF;
    END LOOP;
    
    -- Add 4% Health and Education Cess
    v_tax := v_tax * 1.04;
    
    RETURN ROUND(v_tax, 0);
END;
$$ LANGUAGE plpgsql;

-- ============================================================
-- 18. TRIGGERS FOR AUTO-UPDATES
-- ============================================================

-- Function to update timestamp
CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Apply trigger to all tables with updated_at
CREATE TRIGGER update_employees_updated_at
    BEFORE UPDATE ON employees
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER update_salary_structures_updated_at
    BEFORE UPDATE ON salary_structures
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER update_payslips_updated_at
    BEFORE UPDATE ON payslips
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER update_tax_declarations_updated_at
    BEFORE UPDATE ON tax_declarations
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();

-- ============================================================
-- 19. INSERT DEFAULT COMPANY SETTINGS
-- ============================================================
INSERT INTO company_settings (company_name) VALUES ('Simplify Payroll');

-- ============================================================
-- 20. VIEWS FOR EASY REPORTING
-- ============================================================

-- Employee Payroll Summary View
CREATE OR REPLACE VIEW v_employee_payroll_summary AS
SELECT 
    e.id,
    e.employee_id,
    e.name,
    e.designation_id,
    d.name as designation,
    e.band,
    l.name as location,
    l.state,
    e.pan_no,
    e.uan,
    ss.basic,
    ss.hra,
    ss.special_allowance,
    ss.gross_salary,
    ss.epf_employee,
    ss.esi_employee,
    ss.pf_company,
    ss.pension_company,
    ss.esi_company,
    ss.gratuity,
    ss.ctc,
    e.package_yearly,
    e.package_monthly,
    e.is_active
FROM employees e
LEFT JOIN salary_structures ss ON e.id = ss.employee_id AND ss.is_current = TRUE
LEFT JOIN designations d ON e.designation_id = d.id
LEFT JOIN locations l ON e.location_id = l.id;

-- Monthly Payroll Summary View
CREATE OR REPLACE VIEW v_monthly_payroll_summary AS
SELECT 
    pp.period_name,
    pp.period_year,
    pp.period_month,
    COUNT(p.id) as total_employees,
    SUM(p.gross_earnings) as total_gross,
    SUM(p.total_deductions) as total_deductions,
    SUM(p.net_salary) as total_net_pay,
    SUM(p.pf_company + p.pension_company + p.esi_company + p.gratuity) as total_employer_contribution,
    pr.status
FROM pay_periods pp
LEFT JOIN payroll_runs pr ON pp.id = pr.pay_period_id
LEFT JOIN payslips p ON pr.id = p.payroll_run_id
GROUP BY pp.id, pp.period_name, pp.period_year, pp.period_month, pr.status;

-- ============================================================
-- SCHEMA SETUP COMPLETE!
-- ============================================================
