import { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import {
  Upload,
  FileSpreadsheet,
  Download,
  AlertCircle,
  CheckCircle,
  Send,
  Eye,
  X,
  IndianRupee,
} from 'lucide-react';
import {
  Card,
  CardHeader,
  CardTitle,
  CardDescription,
  CardContent,
  Button,
  Select,
  Switch,
  Badge,
  Table,
  TableHeader,
  TableBody,
  TableRow,
  TableHead,
  TableCell,
} from '@/components/ui';
import { bulkPayrollApi, type BulkPreviewResponse, type BulkPayrollResult } from '@/lib/api';
import { formatCurrency, MONTHS } from '@/lib/utils';
import toast from 'react-hot-toast';

export const BulkUpload = () => {
  const [file, setFile] = useState<File | null>(null);
  const [processingMode, setProcessingMode] = useState('full_statutory');
  const [selectedMonth, setSelectedMonth] = useState(new Date().getMonth() + 1);
  const [selectedYear] = useState(new Date().getFullYear());
  const [sendEmails, setSendEmails] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [previewData, setPreviewData] = useState<BulkPreviewResponse | null>(null);
  const [processResult, setProcessResult] = useState<{
    success: boolean;
    message: string;
    processed: number;
    emailsSent: number;
  } | null>(null);

  const onDrop = useCallback((acceptedFiles: File[]) => {
    if (acceptedFiles.length > 0) {
      setFile(acceptedFiles[0]);
      setPreviewData(null);
      setProcessResult(null);
    }
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': ['.xlsx'],
      'application/vnd.ms-excel': ['.xls'],
    },
    maxFiles: 1,
  });

  const handleDownloadTemplate = async () => {
    try {
      await bulkPayrollApi.downloadTemplate();
      toast.success('Template downloaded successfully!');
    } catch {
      toast.error('Failed to download template');
    }
  };

  const handlePreview = async () => {
    if (!file) return;

    setIsLoading(true);
    try {
      const monthStr = `${MONTHS[selectedMonth - 1].label} ${selectedYear}`;
      const response = await bulkPayrollApi.preview(file, processingMode, monthStr);
      setPreviewData(response.data);
      if (response.data.success) {
        toast.success(`Preview generated for ${response.data.employee_count} employees`);
      } else {
        toast.error(response.data.message);
      }
    } catch (error) {
      console.error('Preview failed:', error);
      toast.error('Failed to generate preview');
    } finally {
      setIsLoading(false);
    }
  };

  const handleProcess = async () => {
    if (!file) return;

    setIsLoading(true);
    try {
      const monthStr = `${MONTHS[selectedMonth - 1].label} ${selectedYear}`;
      const response = await bulkPayrollApi.process(file, processingMode, sendEmails, monthStr);
      
      setProcessResult({
        success: response.data.success,
        message: response.data.message,
        processed: response.data.processed_count,
        emailsSent: response.data.emails_sent,
      });

      if (response.data.success) {
        toast.success(`Processed ${response.data.processed_count} payrolls successfully!`);
      }
    } catch (error) {
      console.error('Processing failed:', error);
      toast.error('Failed to process payroll');
    } finally {
      setIsLoading(false);
    }
  };

  const clearFile = () => {
    setFile(null);
    setPreviewData(null);
    setProcessResult(null);
  };

  return (
    <div className="space-y-6 animate-fadeIn">
      {/* Page Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Bulk Payroll Upload</h1>
        <p className="text-gray-500">
          Upload an Excel file to process payroll for multiple employees at once
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Upload Section */}
        <div className="lg:col-span-2 space-y-6">
          {/* File Upload */}
          <Card variant="bordered">
            <CardHeader>
              <CardTitle>Upload Excel File</CardTitle>
              <CardDescription>
                Drag and drop your payroll Excel file or click to browse
              </CardDescription>
            </CardHeader>
            <CardContent>
              {!file ? (
                <div
                  {...getRootProps()}
                  className={`
                    border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-all duration-200
                    ${
                      isDragActive
                        ? 'border-indigo-500 bg-indigo-50'
                        : 'border-gray-300 hover:border-indigo-400 hover:bg-gray-50'
                    }
                  `}
                >
                  <input {...getInputProps()} />
                  <div className="flex flex-col items-center gap-3">
                    <div className="rounded-full bg-indigo-100 p-4">
                      <Upload className="h-8 w-8 text-indigo-600" />
                    </div>
                    <div>
                      <p className="text-sm font-medium text-gray-900">
                        {isDragActive ? 'Drop your file here' : 'Drag & drop your Excel file'}
                      </p>
                      <p className="text-xs text-gray-500 mt-1">
                        Supports .xlsx and .xls files
                      </p>
                    </div>
                    <Button variant="outline" size="sm">
                      Browse Files
                    </Button>
                  </div>
                </div>
              ) : (
                <div className="flex items-center justify-between rounded-lg border border-gray-200 bg-gray-50 p-4">
                  <div className="flex items-center gap-3">
                    <div className="rounded-lg bg-emerald-100 p-2">
                      <FileSpreadsheet className="h-6 w-6 text-emerald-600" />
                    </div>
                    <div>
                      <p className="text-sm font-medium text-gray-900">{file.name}</p>
                      <p className="text-xs text-gray-500">
                        {(file.size / 1024).toFixed(1)} KB
                      </p>
                    </div>
                  </div>
                  <Button variant="ghost" size="sm" onClick={clearFile}>
                    <X className="h-4 w-4" />
                  </Button>
                </div>
              )}

              <div className="mt-4 flex items-center gap-2 text-sm text-gray-500">
                <AlertCircle className="h-4 w-4" />
                <span>
                  Need a template?{' '}
                  <button
                    onClick={handleDownloadTemplate}
                    className="text-indigo-600 hover:text-indigo-700 font-medium"
                  >
                    Download sample Excel
                  </button>
                </span>
              </div>
            </CardContent>
          </Card>

          {/* Preview Table */}
          {previewData && previewData.success && (
            <Card variant="bordered">
              <CardHeader>
                <div className="flex items-center justify-between">
                  <div>
                    <CardTitle>Preview Results</CardTitle>
                    <CardDescription>
                      {previewData.employee_count} employees found
                    </CardDescription>
                  </div>
                  <Badge variant="success">
                    <CheckCircle className="h-3 w-3 mr-1" />
                    Ready to Process
                  </Badge>
                </div>
              </CardHeader>
              <CardContent>
                <div className="overflow-x-auto">
                  <Table>
                    <TableHeader>
                      <TableRow>
                        <TableHead>Employee</TableHead>
                        <TableHead className="text-right">Gross</TableHead>
                        <TableHead className="text-right">Basic</TableHead>
                        <TableHead className="text-right">HRA</TableHead>
                        <TableHead className="text-right">Special</TableHead>
                        <TableHead className="text-right">PF</TableHead>
                        <TableHead className="text-right">ESI</TableHead>
                        <TableHead className="text-right">PT</TableHead>
                        <TableHead className="text-right">Net</TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      {previewData.preview_data.map((emp: BulkPayrollResult, index: number) => (
                        <TableRow key={index}>
                          <TableCell>
                            <div>
                              <p className="font-medium">{emp.name}</p>
                              <p className="text-xs text-gray-500">{emp.email}</p>
                            </div>
                          </TableCell>
                          <TableCell className="text-right font-medium">
                            {formatCurrency(emp.monthly_salary)}
                          </TableCell>
                          <TableCell className="text-right">
                            {formatCurrency(emp.basic_salary)}
                          </TableCell>
                          <TableCell className="text-right">
                            {formatCurrency(emp.hra)}
                          </TableCell>
                          <TableCell className="text-right">
                            {formatCurrency(emp.special_allowance)}
                          </TableCell>
                          <TableCell className="text-right text-red-600">
                            -{formatCurrency(emp.pf_employee)}
                          </TableCell>
                          <TableCell className="text-right text-red-600">
                            -{formatCurrency(emp.esi_employee)}
                          </TableCell>
                          <TableCell className="text-right text-red-600">
                            -{formatCurrency(emp.professional_tax)}
                          </TableCell>
                          <TableCell className="text-right font-bold text-emerald-600">
                            {formatCurrency(emp.net_salary)}
                          </TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </div>

                {/* Summary */}
                <div className="mt-4 grid grid-cols-2 md:grid-cols-4 gap-4">
                  <div className="rounded-lg bg-gray-50 p-3">
                    <p className="text-xs text-gray-500">Total Gross</p>
                    <p className="text-lg font-bold text-gray-900">
                      {formatCurrency(previewData.summary.total_gross)}
                    </p>
                  </div>
                  <div className="rounded-lg bg-red-50 p-3">
                    <p className="text-xs text-red-600">Total Deductions</p>
                    <p className="text-lg font-bold text-red-700">
                      {formatCurrency(previewData.summary.total_deductions)}
                    </p>
                  </div>
                  <div className="rounded-lg bg-emerald-50 p-3">
                    <p className="text-xs text-emerald-600">Total Net</p>
                    <p className="text-lg font-bold text-emerald-700">
                      {formatCurrency(previewData.summary.total_net)}
                    </p>
                  </div>
                  <div className="rounded-lg bg-indigo-50 p-3">
                    <p className="text-xs text-indigo-600">Total PF</p>
                    <p className="text-lg font-bold text-indigo-700">
                      {formatCurrency(previewData.summary.total_pf)}
                    </p>
                  </div>
                </div>
              </CardContent>
            </Card>
          )}

          {/* Process Result */}
          {processResult && (
            <Card variant="bordered" className={processResult.success ? 'border-emerald-200 bg-emerald-50' : 'border-red-200 bg-red-50'}>
              <CardContent className="py-6">
                <div className="flex items-center gap-4">
                  {processResult.success ? (
                    <CheckCircle className="h-12 w-12 text-emerald-600" />
                  ) : (
                    <AlertCircle className="h-12 w-12 text-red-600" />
                  )}
                  <div>
                    <h3 className={`text-lg font-semibold ${processResult.success ? 'text-emerald-900' : 'text-red-900'}`}>
                      {processResult.success ? 'Payroll Processed Successfully!' : 'Processing Failed'}
                    </h3>
                    <p className={`text-sm ${processResult.success ? 'text-emerald-700' : 'text-red-700'}`}>
                      {processResult.message}
                    </p>
                    {processResult.success && (
                      <div className="mt-2 flex gap-4 text-sm">
                        <span className="text-emerald-600">
                          ✓ {processResult.processed} payrolls processed
                        </span>
                        {sendEmails && (
                          <span className="text-emerald-600">
                            ✓ {processResult.emailsSent} emails sent
                          </span>
                        )}
                      </div>
                    )}
                  </div>
                </div>
              </CardContent>
            </Card>
          )}
        </div>

        {/* Settings Sidebar */}
        <div className="space-y-6">
          {/* Processing Options */}
          <Card variant="bordered">
            <CardHeader>
              <CardTitle>Processing Options</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <Select
                label="Processing Mode"
                value={processingMode}
                onChange={(e) => setProcessingMode(e.target.value)}
                options={[
                  { value: 'full_statutory', label: 'Full Statutory (PF, ESI, PT, TDS)' },
                  { value: 'basic_only', label: 'Basic Only (HRA, Basic, Special)' },
                ]}
              />

              <Select
                label="Payroll Month"
                value={selectedMonth}
                onChange={(e) => setSelectedMonth(Number(e.target.value))}
                options={MONTHS.map((m) => ({ value: m.value, label: m.label }))}
              />

              <div className="pt-2">
                <Switch
                  checked={sendEmails}
                  onChange={setSendEmails}
                  label="Send Email Payslips"
                  description="Email payslips to employees after processing"
                />
              </div>
            </CardContent>
          </Card>

          {/* Actions */}
          <Card variant="bordered">
            <CardHeader>
              <CardTitle>Actions</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              <Button
                className="w-full"
                variant="outline"
                onClick={handlePreview}
                disabled={!file || isLoading}
                isLoading={isLoading}
                leftIcon={<Eye className="h-4 w-4" />}
              >
                Preview Payroll
              </Button>
              <Button
                className="w-full"
                onClick={handleProcess}
                disabled={!file || !previewData?.success || isLoading}
                isLoading={isLoading}
                leftIcon={sendEmails ? <Send className="h-4 w-4" /> : <IndianRupee className="h-4 w-4" />}
              >
                {sendEmails ? 'Process & Send Emails' : 'Process Payroll'}
              </Button>
              <Button
                className="w-full"
                variant="secondary"
                onClick={handleDownloadTemplate}
                leftIcon={<Download className="h-4 w-4" />}
              >
                Download Template
              </Button>
            </CardContent>
          </Card>

          {/* Salary Breakdown Info */}
          <Card variant="bordered">
            <CardHeader>
              <CardTitle>Salary Breakdown</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3 text-sm">
                <div className="flex justify-between">
                  <span className="text-gray-500">Basic Salary</span>
                  <span className="font-medium text-gray-900">41%</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-500">HRA</span>
                  <span className="font-medium text-gray-900">20.5%</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-500">Special Allowance</span>
                  <span className="font-medium text-gray-900">38.5%</span>
                </div>
                <hr className="my-2" />
                <div className="flex justify-between">
                  <span className="text-gray-700 font-medium">Total</span>
                  <span className="font-bold text-indigo-600">100%</span>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
};
