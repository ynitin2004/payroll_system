import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL;

if (!API_BASE_URL && import.meta.env.PROD) {
  throw new Error(
    'Missing VITE_API_URL environment variable. Please set it to your backend URL.'
  );
}

export const api = axios.create({
  baseURL: API_BASE_URL || 'http://localhost:8000',
  headers: {
    'Content-Type': 'application/json',
  },
});

// Types
export interface HealthStatus {
  status: string;
  service: string;
  version: string;
  database: {
    connected: boolean;
    company_name?: string;
  };
  features: Record<string, boolean>;
}

export interface SalaryBreakdown {
  basic_percent: number;
  hra_percent: number;
  special_allowance_percent: number;
}

export interface BulkPayrollResult {
  employee_code: string;
  name: string;
  email: string;
  monthly_salary: number;
  basic_salary: number;
  hra: number;
  special_allowance: number;
  days_worked: number;
  lop_days: number;
  lop_deduction: number;
  pf_employee: number;
  esi_employee: number;
  professional_tax: number;
  tds: number;
  total_deductions: number;
  net_salary: number;
}

export interface BulkPreviewResponse {
  success: boolean;
  message: string;
  employee_count: number;
  validation_errors: string[];
  preview_data: BulkPayrollResult[];
  summary: {
    total_gross: number;
    total_deductions: number;
    total_net: number;
    total_pf: number;
    total_esi: number;
    total_pt: number;
    total_tds: number;
  };
}

export interface BulkProcessResponse {
  success: boolean;
  message: string;
  processed_count: number;
  failed_count: number;
  emails_sent: number;
  emails_failed: number;
  summary: {
    total_gross: number;
    total_deductions: number;
    total_net: number;
  };
  details?: BulkPayrollResult[];
}

export interface SingleCalculationResult {
  success: boolean;
  data: {
    gross_salary: number;
    basic_salary: number;
    hra: number;
    special_allowance: number;
    lop_deduction: number;
    lop_days: number;
    pf_employee: number;
    pf_employer: number;
    esi_employee: number;
    esi_employer: number;
    professional_tax: number;
    tds: number;
    total_deductions: number;
    net_salary: number;
    processing_option: string;
  };
}

export interface StatutoryRates {
  pf_employee: string;
  pf_employer: string;
  pf_ceiling: string;
  esi_employee: string;
  esi_employer: string;
  esi_ceiling: string;
  gratuity: string;
}

// API Functions

// Health & Status
export const getHealth = () => api.get<HealthStatus>('/health');
export const getApiStatus = () => api.get('/api/status');

// Bulk Payroll APIs
export const bulkPayrollApi = {
  health: () => api.get('/api/bulk-payroll/health'),
  
  downloadTemplate: async () => {
    const response = await api.get('/api/bulk-payroll/template', { 
      responseType: 'blob' 
    });
    const url = window.URL.createObjectURL(new Blob([response.data]));
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', 'payroll_template.xlsx');
    document.body.appendChild(link);
    link.click();
    link.remove();
  },
  
  preview: async (file: File, processingMode: string, month?: string) => {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('processing_mode', processingMode);
    if (month) formData.append('month', month);
    
    return api.post<BulkPreviewResponse>('/api/bulk-payroll/preview', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
  
  process: async (file: File, processingMode: string, sendEmails: boolean, month?: string) => {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('processing_mode', processingMode);
    formData.append('send_emails', String(sendEmails));
    if (month) formData.append('month', month);
    
    return api.post<BulkProcessResponse>('/api/bulk-payroll/process', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
  
  calculateSingle: (data: {
    gross_salary: number;
    total_working_days: number;
    working_days: number;
    state: string;
    processing_mode: string;
  }) => {
    const formData = new FormData();
    formData.append('monthly_salary', data.gross_salary.toString());
    formData.append('working_days', data.working_days.toString());
    formData.append('total_working_days', data.total_working_days.toString());
    formData.append('state', data.state);
    formData.append('processing_mode', data.processing_mode);
    
    return api.post<SingleCalculationResult>('/api/bulk-payroll/calculate-single', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
};

// India Payroll Calculator APIs
export const calculatorApi = {
  health: () => api.get('/api/india-payroll/health'),
  
  calculatePF: (basic_salary: number) => 
    api.post('/api/india-payroll/calculate/pf', { basic_salary }),
  
  calculateESI: (gross_salary: number) => 
    api.post('/api/india-payroll/calculate/esi', { gross_salary }),
  
  calculatePT: (gross_salary: number, state: string) => 
    api.post('/api/india-payroll/calculate/pt', { gross_salary, state }),
  
  calculateTDS: (annual_income: number, regime: string, deductions?: Record<string, number>) => 
    api.post('/api/india-payroll/calculate/tds', { annual_income, regime, deductions }),
  
  quickCalculation: (data: {
    gross_salary: number;
    state: string;
    regime: string;
  }) => api.post('/api/india-payroll/quick-calculation', data),
  
  compareTaxRegimes: (annual_income: number) => 
    api.post('/api/india-payroll/compare-tax-regimes', { annual_income }),
};
