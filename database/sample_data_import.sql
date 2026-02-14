-- ============================================================
-- EMPLOYEE DATA IMPORT TEMPLATE
-- Based on your Excel structure
-- ============================================================
-- Run this AFTER running supabase_schema.sql

-- First, add some locations
INSERT INTO locations (name, state, pt_applicable, pt_amount) VALUES
('Bangalore', 'Karnataka', TRUE, 200),
('Mumbai', 'Maharashtra', TRUE, 200),
('Delhi', 'Delhi', FALSE, 0),
('Hyderabad', 'Telangana', TRUE, 200),
('Chennai', 'Tamil Nadu', TRUE, 208),
('Pune', 'Maharashtra', TRUE, 200),
('Noida', 'Uttar Pradesh', FALSE, 0),
('Gurugram', 'Haryana', FALSE, 0);

-- Add some designations
INSERT INTO designations (name, band) VALUES
('Software Engineer', 'L1'),
('Senior Software Engineer', 'L2'),
('Tech Lead', 'L3'),
('Engineering Manager', 'L4'),
('Associate', 'A1'),
('Senior Associate', 'A2'),
('Manager', 'M1'),
('Senior Manager', 'M2'),
('Director', 'D1'),
('HR Executive', 'HR1'),
('HR Manager', 'HR2'),
('Finance Executive', 'F1'),
('Finance Manager', 'F2');

-- ============================================================
-- SAMPLE EMPLOYEE INSERT
-- Replace values with your actual data from Excel
-- ============================================================

/*
Excel Column Mapping:
--------------------
Employee ID -> employee_id
Name -> name
Father's Name -> father_name
Mother's Name -> mother_name
Joining Date -> joining_date
Release Date -> release_date
Designation -> designation_id (lookup)
Band -> band
PAN No -> pan_no
Address -> address
Mobile No -> mobile_no
Email ID Official -> email_official
Email ID Personal -> email_personal
Spouse Name -> spouse_name
Emergency Contact No -> emergency_contact_no
Reporting Manager -> reporting_manager_id
Laptop Serial No -> laptop_serial_no
State -> state
Location -> location_id (lookup)
Package Yearly -> package_yearly
Package Monthly -> package_monthly
UAN -> uan
*/

-- Example Employee Insert (replace with your data)
INSERT INTO employees (
    employee_id,
    name,
    father_name,
    mother_name,
    spouse_name,
    joining_date,
    release_date,
    band,
    pan_no,
    address,
    mobile_no,
    email_official,
    email_personal,
    emergency_contact_no,
    laptop_serial_no,
    state,
    package_yearly,
    package_monthly,
    uan,
    is_active
) VALUES (
    'EMP001',           -- Employee ID
    'Employee Name',    -- Name
    'Father Name',      -- Father's Name
    'Mother Name',      -- Mother's Name
    'Spouse Name',      -- Spouse Name
    '2024-01-15',       -- Joining Date (YYYY-MM-DD)
    NULL,               -- Release Date (NULL if active)
    'L1',               -- Band
    'ABCDE1234F',       -- PAN No
    '123 Street, City', -- Address
    '9876543210',       -- Mobile No
    'emp@company.com',  -- Email ID Official
    'emp@gmail.com',    -- Email ID Personal
    '9876543211',       -- Emergency Contact No
    'LAP-12345',        -- Laptop Serial No
    'Karnataka',        -- State
    1200000,            -- Package Yearly
    100000,             -- Package Monthly
    '123456789012',     -- UAN
    TRUE                -- Is Active
);

-- ============================================================
-- SAMPLE SALARY STRUCTURE INSERT
-- ============================================================

/*
Excel Column Mapping for Salary:
-------------------------------
Days in Month -> (calculated in payslip)
Payable Days -> (calculated in payslip)
Basic -> basic
HRA -> hra
Special Allowance -> special_allowance
Gross -> (calculated: basic + hra + special_allowance)
EPF (Employee) -> epf_employee
ESI (Employee) -> esi_employee
PF Company -> pf_company
Pension Company -> pension_company
ESI Company -> esi_company
Gratuity -> gratuity
CTC -> ctc
*/

-- Example Salary Structure Insert
-- First get the employee UUID, then insert salary structure
DO $$
DECLARE
    v_emp_id UUID;
BEGIN
    -- Get employee ID
    SELECT id INTO v_emp_id FROM employees WHERE employee_id = 'EMP001';
    
    -- Insert salary structure
    INSERT INTO salary_structures (
        employee_id,
        effective_from,
        basic,
        hra,
        special_allowance,
        epf_employee,
        esi_employee,
        pf_company,
        pension_company,
        esi_company,
        gratuity,
        ctc,
        is_current
    ) VALUES (
        v_emp_id,
        '2024-01-01',       -- Effective From
        40000,              -- Basic
        20000,              -- HRA
        25000,              -- Special Allowance
        4800,               -- EPF Employee (12% of 15000 or Basic, whichever is less)
        0,                  -- ESI Employee (0.75% if gross < 21000)
        3600,               -- PF Company (employer share)
        1200,               -- Pension Company (8.33% of 15000)
        0,                  -- ESI Company (3.25% if gross < 21000)
        4000,               -- Gratuity (4.81% of Basic)
        108000,             -- CTC (Monthly)
        TRUE                -- Is Current
    );
END $$;

-- ============================================================
-- SAMPLE TAX DECLARATION INSERT
-- ============================================================

/*
Excel Column Mapping for Tax:
----------------------------
Rent Paid -> rent_paid
Salary from Other Employer -> salary_from_other_employer
Income from House Property -> income_from_house_property
Interest Paid on Loan -> interest_paid_on_loan
Income from Other Source -> income_from_other_source
TDS -> (calculated)
Pro Tax -> (calculated based on state)
Net Salary/Take Home -> (calculated)
Total Income -> total_income
HRA Exemption -> hra_exemption
80C Deduction -> section_80c_amount
80D Deduction Self/Family -> section_80d_self_family
80D Parents -> section_80d_parents
80D Parents Seniority -> section_80d_parents_senior
80E (Education Loan Interest) -> section_80e_interest
80G (Donations) -> section_80g_donation_amount
80TTA/80TTB -> section_80tta_80ttb_interest
80CCD(1B) NPS -> section_80ccd_1b_nps
Standard Deduction -> standard_deduction (default 50000)
Total Deductions -> total_deductions
Taxable Income -> taxable_income
Tax Regime -> tax_regime (OLD/NEW)
Tax Payable Annual -> tax_payable_annual
TDS Deducted So Far -> (tracked in payslips)
Remaining Tax -> (calculated)
TDS This Month -> (calculated)
Landlord PAN -> landlord_pan
*/

-- Example Tax Declaration Insert
DO $$
DECLARE
    v_emp_id UUID;
BEGIN
    SELECT id INTO v_emp_id FROM employees WHERE employee_id = 'EMP001';
    
    INSERT INTO tax_declarations (
        employee_id,
        financial_year,
        tax_regime,
        income_from_other_source,
        salary_from_other_employer,
        income_from_house_property,
        interest_paid_on_loan,
        rent_paid,
        landlord_pan,
        section_80c_amount,
        section_80d_self_family,
        section_80d_parents,
        section_80d_parents_senior,
        section_80e_interest,
        section_80g_donation_amount,
        section_80tta_80ttb_interest,
        section_80tta_80ttb_type,
        section_80ccd_1b_nps,
        status
    ) VALUES (
        v_emp_id,
        '2024-25',          -- Financial Year
        'NEW',              -- Tax Regime (OLD/NEW)
        0,                  -- Income from Other Source
        0,                  -- Salary from Other Employer
        0,                  -- Income from House Property
        0,                  -- Interest Paid on Loan
        15000,              -- Rent Paid (monthly)
        'LNDPAN1234F',      -- Landlord PAN
        150000,             -- 80C Deduction
        25000,              -- 80D Self/Family
        50000,              -- 80D Parents
        TRUE,               -- Parents are Senior Citizens
        0,                  -- 80E Education Loan Interest
        10000,              -- 80G Donations
        10000,              -- 80TTA/80TTB Interest
        '80TTA',            -- Type (80TTA for non-seniors, 80TTB for seniors)
        50000,              -- NPS Contribution
        'SUBMITTED'         -- Status
    );
END $$;

-- ============================================================
-- BULK INSERT TEMPLATE
-- Use this pattern to insert multiple employees
-- ============================================================

-- You can use this format for bulk inserts
-- COPY employees (employee_id, name, father_name, ...) FROM STDIN WITH CSV HEADER;

-- Or use Supabase's Table Editor to import CSV directly:
-- 1. Go to Table Editor
-- 2. Select 'employees' table
-- 3. Click 'Insert' -> 'Import data from CSV'
-- 4. Upload your Excel file saved as CSV
