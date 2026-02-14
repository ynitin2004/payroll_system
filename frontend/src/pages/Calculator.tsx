import { useState } from 'react';
import {
  Calculator as CalcIcon,
  IndianRupee,
  TrendingUp,
  TrendingDown,
  Info,
  RefreshCw,
  Wallet,
  Building2,
  Receipt,
  ArrowRight,
  Sparkles,
} from 'lucide-react';
import {
  Card,
  CardHeader,
  CardTitle,
  CardDescription,
  CardContent,
  Button,
  Input,
  Select,
} from '@/components/ui';
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip } from 'recharts';
import { bulkPayrollApi, type SingleCalculationResult } from '@/lib/api';
import { formatCurrency, INDIAN_STATES } from '@/lib/utils';
import toast from 'react-hot-toast';

export const Calculator = () => {
  const [grossSalary, setGrossSalary] = useState('50000');
  const [totalWorkingDays, setTotalWorkingDays] = useState('26');
  const [workingDays, setWorkingDays] = useState('26');
  const [state, setState] = useState('MH');
  const [processingMode, setProcessingMode] = useState('full_statutory');
  const [isLoading, setIsLoading] = useState(false);
  const [result, setResult] = useState<SingleCalculationResult['data'] | null>(null);

  const handleCalculate = async () => {
    if (!grossSalary || parseFloat(grossSalary) <= 0) {
      toast.error('Please enter a valid gross salary');
      return;
    }

    setIsLoading(true);
    try {
      const response = await bulkPayrollApi.calculateSingle({
        gross_salary: parseFloat(grossSalary),
        total_working_days: parseInt(totalWorkingDays),
        working_days: parseInt(workingDays),
        state,
        processing_mode: processingMode,
      });

      if (response.data.success) {
        setResult(response.data.data);
        toast.success('Calculation completed!');
      } else {
        toast.error('Calculation failed');
      }
    } catch (error) {
      console.error('Calculation error:', error);
      toast.error('Failed to calculate. Make sure the backend is running.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleReset = () => {
    setGrossSalary('50000');
    setTotalWorkingDays('26');
    setWorkingDays('26');
    setState('MH');
    setProcessingMode('full_statutory');
    setResult(null);
  };

  const earningsData = result
    ? [
        { name: 'Basic', value: result.basic_salary, color: '#4f46e5' },
        { name: 'HRA', value: result.hra, color: '#7c3aed' },
        { name: 'Special Allowance', value: result.special_allowance, color: '#a78bfa' },
      ]
    : [];

  const deductionsData = result
    ? [
        { name: 'LOP', value: result.lop_deduction, color: '#f59e0b' },
        { name: 'PF', value: result.pf_employee, color: '#64748b' },
        { name: 'ESI', value: result.esi_employee, color: '#94a3b8' },
        { name: 'PT', value: result.professional_tax, color: '#cbd5e1' },
        { name: 'TDS', value: result.tds, color: '#475569' },
      ].filter((item) => item.value > 0)
    : [];

  return (
    <div className="space-y-8 animate-fadeIn">
      {/* Page Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-slate-800">Salary Calculator</h1>
          <p className="text-slate-500 mt-1">
            Calculate salary breakdown with Indian statutory deductions
          </p>
        </div>
        {result && (
          <div className="hidden md:flex items-center gap-2 text-sm text-slate-500">
            <Sparkles className="h-4 w-4 text-amber-500" />
            <span>Calculation complete</span>
          </div>
        )}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        {/* Calculator Form - Left Side */}
        <div className="lg:col-span-4">
          <Card className="bg-white shadow-lg shadow-slate-200/50 border-0 sticky top-6">
            <CardHeader className="border-b border-slate-100 bg-slate-50/50">
              <CardTitle className="flex items-center gap-3 text-slate-800">
                <div className="p-2 bg-indigo-100 rounded-lg">
                  <CalcIcon className="h-5 w-5 text-indigo-600" />
                </div>
                Quick Calculator
              </CardTitle>
              <CardDescription className="text-slate-500">
                Enter salary details to get instant breakdown
              </CardDescription>
            </CardHeader>
            <CardContent className="p-6 space-y-5">
              <Input
                label="Gross Salary (₹)"
                type="number"
                value={grossSalary}
                onChange={(e) => setGrossSalary(e.target.value)}
                placeholder="Enter gross salary"
                leftIcon={<IndianRupee className="h-4 w-4" />}
              />

              <div className="grid grid-cols-2 gap-3">
                <Input
                  label="Month Days"
                  type="number"
                  value={totalWorkingDays}
                  onChange={(e) => setTotalWorkingDays(e.target.value)}
                  placeholder="26"
                  min="1"
                  max="31"
                />
                <Input
                  label="Days Worked"
                  type="number"
                  value={workingDays}
                  onChange={(e) => setWorkingDays(e.target.value)}
                  placeholder="26"
                  min="0"
                  max="31"
                />
              </div>
              {parseInt(workingDays) < parseInt(totalWorkingDays) && (
                <p className="text-xs text-amber-600 bg-amber-50 px-3 py-1.5 rounded-lg">
                  LOP: {parseInt(totalWorkingDays) - parseInt(workingDays)} day(s) will be deducted
                </p>
              )}

              <Select
                label="State"
                value={state}
                onChange={(e) => setState(e.target.value)}
                options={INDIAN_STATES}
              />

              <Select
                label="Processing Mode"
                value={processingMode}
                onChange={(e) => setProcessingMode(e.target.value)}
                options={[
                  { value: 'full_statutory', label: 'Full Statutory' },
                  { value: 'basic_only', label: 'Basic Only' },
                ]}
              />

              <div className="pt-4 space-y-3">
                <Button
                  className="w-full bg-gradient-to-r from-indigo-600 to-violet-600 hover:from-indigo-700 hover:to-violet-700 shadow-lg shadow-indigo-200"
                  onClick={handleCalculate}
                  isLoading={isLoading}
                  leftIcon={<CalcIcon className="h-4 w-4" />}
                >
                  Calculate Salary
                </Button>
                <Button
                  className="w-full"
                  variant="outline"
                  onClick={handleReset}
                  leftIcon={<RefreshCw className="h-4 w-4" />}
                >
                  Reset
                </Button>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Results - Right Side */}
        <div className="lg:col-span-8 space-y-6">
          {result ? (
            <>
              {/* Main Result Card */}
              <Card className="bg-gradient-to-br from-slate-800 to-slate-900 text-white shadow-2xl border-0 overflow-hidden">
                <CardContent className="p-0">
                  <div className="grid grid-cols-3 divide-x divide-slate-700">
                    {/* Gross */}
                    <div className="p-6 text-center">
                      <div className="inline-flex items-center justify-center w-12 h-12 rounded-xl bg-white/10 mb-3">
                        <Wallet className="h-6 w-6 text-slate-300" />
                      </div>
                      <p className="text-slate-400 text-sm mb-1">Gross Salary</p>
                      <p className="text-2xl font-bold">{formatCurrency(result.gross_salary)}</p>
                    </div>
                    {/* Arrow */}
                    <div className="p-6 text-center relative">
                      <div className="absolute left-0 top-1/2 -translate-y-1/2 -translate-x-1/2 w-8 h-8 bg-slate-800 rounded-full flex items-center justify-center border-4 border-slate-700">
                        <ArrowRight className="h-4 w-4 text-slate-400" />
                      </div>
                      <div className="inline-flex items-center justify-center w-12 h-12 rounded-xl bg-rose-500/20 mb-3">
                        <Receipt className="h-6 w-6 text-rose-400" />
                      </div>
                      <p className="text-slate-400 text-sm mb-1">Deductions</p>
                      <p className="text-2xl font-bold text-rose-400">-{formatCurrency(result.total_deductions)}</p>
                    </div>
                    {/* Net */}
                    <div className="p-6 text-center relative">
                      <div className="absolute left-0 top-1/2 -translate-y-1/2 -translate-x-1/2 w-8 h-8 bg-slate-800 rounded-full flex items-center justify-center border-4 border-slate-700">
                        <ArrowRight className="h-4 w-4 text-slate-400" />
                      </div>
                      <div className="inline-flex items-center justify-center w-12 h-12 rounded-xl bg-emerald-500/20 mb-3">
                        <IndianRupee className="h-6 w-6 text-emerald-400" />
                      </div>
                      <p className="text-slate-400 text-sm mb-1">Take Home</p>
                      <p className="text-2xl font-bold text-emerald-400">{formatCurrency(result.net_salary)}</p>
                    </div>
                  </div>
                </CardContent>
              </Card>

              {/* Earnings & Deductions */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {/* Earnings */}
                <Card className="bg-white shadow-lg shadow-slate-200/50 border-0">
                  <CardHeader className="pb-2">
                    <CardTitle className="flex items-center gap-2 text-lg text-slate-800">
                      <div className="p-1.5 bg-emerald-100 rounded-lg">
                        <TrendingUp className="h-4 w-4 text-emerald-600" />
                      </div>
                      Earnings Breakdown
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="flex items-center gap-6">
                      <div className="w-36 h-36">
                        <ResponsiveContainer width="100%" height="100%">
                          <PieChart>
                            <Pie
                              data={earningsData}
                              cx="50%"
                              cy="50%"
                              innerRadius={35}
                              outerRadius={60}
                              dataKey="value"
                              strokeWidth={0}
                            >
                              {earningsData.map((entry, index) => (
                                <Cell key={`cell-${index}`} fill={entry.color} />
                              ))}
                            </Pie>
                            <Tooltip formatter={(value) => formatCurrency(Number(value))} />
                          </PieChart>
                        </ResponsiveContainer>
                      </div>
                      <div className="flex-1 space-y-4">
                        <div className="space-y-3">
                          <div className="flex justify-between items-center">
                            <div className="flex items-center gap-2">
                              <div className="w-3 h-3 rounded-full bg-indigo-600" />
                              <span className="text-sm text-slate-600">Basic (41%)</span>
                            </div>
                            <span className="font-semibold text-slate-800">{formatCurrency(result.basic_salary)}</span>
                          </div>
                          <div className="flex justify-between items-center">
                            <div className="flex items-center gap-2">
                              <div className="w-3 h-3 rounded-full bg-violet-600" />
                              <span className="text-sm text-slate-600">HRA (20.5%)</span>
                            </div>
                            <span className="font-semibold text-slate-800">{formatCurrency(result.hra)}</span>
                          </div>
                          <div className="flex justify-between items-center">
                            <div className="flex items-center gap-2">
                              <div className="w-3 h-3 rounded-full bg-violet-400" />
                              <span className="text-sm text-slate-600">Special (38.5%)</span>
                            </div>
                            <span className="font-semibold text-slate-800">{formatCurrency(result.special_allowance)}</span>
                          </div>
                        </div>
                        <div className="pt-3 border-t border-slate-100">
                          <div className="flex justify-between items-center">
                            <span className="font-medium text-slate-700">Total Earnings</span>
                            <span className="font-bold text-lg text-emerald-600">
                              {formatCurrency(result.gross_salary)}
                            </span>
                          </div>
                        </div>
                      </div>
                    </div>
                  </CardContent>
                </Card>

                {/* Deductions */}
                <Card className="bg-white shadow-lg shadow-slate-200/50 border-0">
                  <CardHeader className="pb-2">
                    <CardTitle className="flex items-center gap-2 text-lg text-slate-800">
                      <div className="p-1.5 bg-rose-100 rounded-lg">
                        <TrendingDown className="h-4 w-4 text-rose-600" />
                      </div>
                      Deductions Breakdown
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="flex items-center gap-6">
                      <div className="w-36 h-36">
                        <ResponsiveContainer width="100%" height="100%">
                          <PieChart>
                            <Pie
                              data={deductionsData.length > 0 ? deductionsData : [{ name: 'None', value: 1, color: '#e2e8f0' }]}
                              cx="50%"
                              cy="50%"
                              innerRadius={35}
                              outerRadius={60}
                              dataKey="value"
                              strokeWidth={0}
                            >
                              {(deductionsData.length > 0 ? deductionsData : [{ name: 'None', value: 1, color: '#e2e8f0' }]).map((entry, index) => (
                                <Cell key={`cell-${index}`} fill={entry.color} />
                              ))}
                            </Pie>
                            <Tooltip formatter={(value) => formatCurrency(Number(value))} />
                          </PieChart>
                        </ResponsiveContainer>
                      </div>
                      <div className="flex-1 space-y-4">
                        <div className="space-y-3">
                          {result.lop_deduction > 0 && (
                            <div className="flex justify-between items-center">
                              <div className="flex items-center gap-2">
                                <div className="w-3 h-3 rounded-full bg-amber-500" />
                                <span className="text-sm text-slate-600">LOP ({result.lop_days} days)</span>
                              </div>
                              <span className="font-semibold text-amber-600">-{formatCurrency(result.lop_deduction)}</span>
                            </div>
                          )}
                          <div className="flex justify-between items-center">
                            <div className="flex items-center gap-2">
                              <div className="w-3 h-3 rounded-full bg-slate-600" />
                              <span className="text-sm text-slate-600">PF (12%)</span>
                            </div>
                            <span className="font-semibold text-slate-800">-{formatCurrency(result.pf_employee)}</span>
                          </div>
                          <div className="flex justify-between items-center">
                            <div className="flex items-center gap-2">
                              <div className="w-3 h-3 rounded-full bg-slate-400" />
                              <span className="text-sm text-slate-600">ESI (0.75%)</span>
                            </div>
                            <span className="font-semibold text-slate-800">-{formatCurrency(result.esi_employee)}</span>
                          </div>
                          <div className="flex justify-between items-center">
                            <div className="flex items-center gap-2">
                              <div className="w-3 h-3 rounded-full bg-slate-300" />
                              <span className="text-sm text-slate-600">Prof. Tax</span>
                            </div>
                            <span className="font-semibold text-slate-800">-{formatCurrency(result.professional_tax)}</span>
                          </div>
                          <div className="flex justify-between items-center">
                            <div className="flex items-center gap-2">
                              <div className="w-3 h-3 rounded-full bg-slate-500" />
                              <span className="text-sm text-slate-600">TDS</span>
                            </div>
                            <span className="font-semibold text-slate-800">-{formatCurrency(result.tds)}</span>
                          </div>
                        </div>
                        <div className="pt-3 border-t border-slate-100">
                          <div className="flex justify-between items-center">
                            <span className="font-medium text-slate-700">Total Deductions</span>
                            <span className="font-bold text-lg text-rose-600">
                              -{formatCurrency(result.total_deductions)}
                            </span>
                          </div>
                        </div>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </div>

              {/* Employer Contribution */}
              <Card className="bg-white shadow-lg shadow-slate-200/50 border-0">
                <CardHeader className="pb-2">
                  <CardTitle className="flex items-center gap-2 text-lg text-slate-800">
                    <div className="p-1.5 bg-blue-100 rounded-lg">
                      <Building2 className="h-4 w-4 text-blue-600" />
                    </div>
                    Employer Contribution
                    <span className="text-xs font-normal text-slate-500 ml-2">(Added to CTC)</span>
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                    <div className="rounded-xl bg-gradient-to-br from-slate-50 to-slate-100 p-4 border border-slate-200">
                      <p className="text-xs text-slate-500 font-medium uppercase tracking-wide">Employer PF</p>
                      <p className="text-xl font-bold text-slate-800 mt-1">
                        {formatCurrency(result.pf_employer)}
                      </p>
                      <p className="text-xs text-slate-400 mt-1">12% of Basic</p>
                    </div>
                    <div className="rounded-xl bg-gradient-to-br from-slate-50 to-slate-100 p-4 border border-slate-200">
                      <p className="text-xs text-slate-500 font-medium uppercase tracking-wide">Employer ESI</p>
                      <p className="text-xl font-bold text-slate-800 mt-1">
                        {formatCurrency(result.esi_employer)}
                      </p>
                      <p className="text-xs text-slate-400 mt-1">3.25% of Gross</p>
                    </div>
                    <div className="rounded-xl bg-gradient-to-br from-slate-50 to-slate-100 p-4 border border-slate-200">
                      <p className="text-xs text-slate-500 font-medium uppercase tracking-wide">Employer Cost</p>
                      <p className="text-xl font-bold text-slate-800 mt-1">
                        {formatCurrency(result.pf_employer + result.esi_employer)}
                      </p>
                      <p className="text-xs text-slate-400 mt-1">Total Contribution</p>
                    </div>
                    <div className="rounded-xl bg-gradient-to-br from-indigo-500 to-violet-600 p-4 text-white">
                      <p className="text-xs text-white/80 font-medium uppercase tracking-wide">Total CTC</p>
                      <p className="text-xl font-bold mt-1">
                        {formatCurrency(result.gross_salary + result.pf_employer + result.esi_employer)}
                      </p>
                      <p className="text-xs text-white/60 mt-1">Cost to Company</p>
                    </div>
                  </div>
                </CardContent>
              </Card>
            </>
          ) : (
            /* Empty State */
            <Card className="bg-white shadow-lg shadow-slate-200/50 border-0 h-full flex items-center justify-center min-h-[500px]">
              <CardContent className="text-center py-16">
                <div className="relative inline-block mb-6">
                  <div className="w-24 h-24 rounded-2xl bg-gradient-to-br from-indigo-100 to-violet-100 flex items-center justify-center">
                    <CalcIcon className="h-12 w-12 text-indigo-500" />
                  </div>
                  <div className="absolute -bottom-2 -right-2 w-8 h-8 rounded-full bg-amber-100 flex items-center justify-center">
                    <Sparkles className="h-4 w-4 text-amber-500" />
                  </div>
                </div>
                <h3 className="text-xl font-semibold text-slate-800 mb-2">Enter Salary Details</h3>
                <p className="text-slate-500 max-w-sm mx-auto">
                  Fill in the form on the left to calculate a detailed salary breakdown with all statutory deductions
                </p>
                <div className="mt-8 flex flex-wrap gap-3 justify-center">
                  <div className="px-4 py-2 rounded-full bg-slate-100 text-sm text-slate-600">
                    <span className="font-medium">PF</span> 12% of Basic
                  </div>
                  <div className="px-4 py-2 rounded-full bg-slate-100 text-sm text-slate-600">
                    <span className="font-medium">ESI</span> 0.75% of Gross
                  </div>
                  <div className="px-4 py-2 rounded-full bg-slate-100 text-sm text-slate-600">
                    <span className="font-medium">ESI Ceiling</span> ₹21,000
                  </div>
                </div>
              </CardContent>
            </Card>
          )}
        </div>
      </div>

      {/* Info Section */}
      <Card className="bg-white shadow-lg shadow-slate-200/50 border-0">
        <CardHeader className="border-b border-slate-100">
          <CardTitle className="flex items-center gap-2 text-slate-800">
            <div className="p-1.5 bg-amber-100 rounded-lg">
              <Info className="h-4 w-4 text-amber-600" />
            </div>
            Statutory Compliance Reference
          </CardTitle>
        </CardHeader>
        <CardContent className="p-6">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8">
            <div className="space-y-3">
              <h4 className="font-semibold text-slate-800 flex items-center gap-2">
                <div className="w-2 h-2 rounded-full bg-indigo-500" />
                Provident Fund (PF)
              </h4>
              <ul className="text-sm text-slate-600 space-y-2 pl-4">
                <li>Employee: 12% of Basic</li>
                <li>Employer: 12% of Basic</li>
                <li>Basic ceiling: ₹15,000</li>
              </ul>
            </div>
            <div className="space-y-3">
              <h4 className="font-semibold text-slate-800 flex items-center gap-2">
                <div className="w-2 h-2 rounded-full bg-violet-500" />
                ESI (Employee State Insurance)
              </h4>
              <ul className="text-sm text-slate-600 space-y-2 pl-4">
                <li>Employee: 0.75% of Gross</li>
                <li>Employer: 3.25% of Gross</li>
                <li>Applicable if Gross ≤ ₹21,000</li>
              </ul>
            </div>
            <div className="space-y-3">
              <h4 className="font-semibold text-slate-800 flex items-center gap-2">
                <div className="w-2 h-2 rounded-full bg-emerald-500" />
                Professional Tax
              </h4>
              <ul className="text-sm text-slate-600 space-y-2 pl-4">
                <li>State-wise slabs</li>
                <li>Max ₹200/month (MH)</li>
                <li>Max ₹2,500/year</li>
              </ul>
            </div>
            <div className="space-y-3">
              <h4 className="font-semibold text-slate-800 flex items-center gap-2">
                <div className="w-2 h-2 rounded-full bg-amber-500" />
                TDS (Income Tax)
              </h4>
              <ul className="text-sm text-slate-600 space-y-2 pl-4">
                <li>New regime default</li>
                <li>Progressive slabs</li>
                <li>Section 87A rebate</li>
              </ul>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};
