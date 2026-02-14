import { useEffect, useState } from 'react';
import {
  Users,
  IndianRupee,
  CheckCircle,
  Clock,
  FileText,
  ArrowRight,
  Upload,
  Calculator,
  Settings,
} from 'lucide-react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  AreaChart,
  Area,
} from 'recharts';
import { StatCard } from '@/components/ui';
import { getHealth, getApiStatus } from '@/lib/api';
import { formatCurrency } from '@/lib/utils';

// Mock data for charts
const monthlyPayrollData = [
  { month: 'Jul', amount: 2450000 },
  { month: 'Aug', amount: 2580000 },
  { month: 'Sep', amount: 2620000 },
  { month: 'Oct', amount: 2750000 },
  { month: 'Nov', amount: 2850000 },
  { month: 'Dec', amount: 2920000 },
];

const deductionsData = [
  { name: 'PF', value: 350000, color: '#3b82f6' },
  { name: 'ESI', value: 85000, color: '#6366f1' },
  { name: 'PT', value: 45000, color: '#8b5cf6' },
  { name: 'TDS', value: 280000, color: '#a855f7' },
];

const departmentData = [
  { department: 'Engineering', payroll: 1850000 },
  { department: 'Sales', payroll: 980000 },
  { department: 'Marketing', payroll: 520000 },
  { department: 'HR', payroll: 320000 },
  { department: 'Finance', payroll: 480000 },
];

export const Dashboard = () => {
  const [apiStatus, setApiStatus] = useState<{
    status: string;
    company: string;
    connected: boolean;
  } | null>(null);

  useEffect(() => {
    const fetchStatus = async () => {
      try {
        const [healthRes, statusRes] = await Promise.all([getHealth(), getApiStatus()]);
        setApiStatus({
          status: healthRes.data.status,
          company: statusRes.data.company,
          connected: healthRes.data.database?.connected ?? false,
        });
      } catch (error) {
        console.error('Failed to fetch API status:', error);
        setApiStatus({ status: 'offline', company: 'N/A', connected: false });
      }
    };
    fetchStatus();
  }, []);

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-semibold text-slate-900">Dashboard</h1>
          <p className="text-sm text-slate-500 mt-0.5">Welcome back! Here's your payroll overview.</p>
        </div>
        <div className="flex items-center gap-2">
          <span className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium ${
            apiStatus?.connected 
              ? 'bg-emerald-50 text-emerald-700' 
              : 'bg-red-50 text-red-700'
          }`}>
            <span className={`w-1.5 h-1.5 rounded-full ${apiStatus?.connected ? 'bg-emerald-500' : 'bg-red-500'}`} />
            {apiStatus?.connected ? 'Connected' : 'Offline'}
          </span>
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <StatCard
          title="Total Employees"
          value="108"
          subtitle="Active this month"
          icon={Users}
          variant="primary"
          trend={{ value: 12, isPositive: true }}
        />
        <StatCard
          title="Total Payroll"
          value={formatCurrency(2920000)}
          subtitle="December 2025"
          icon={IndianRupee}
          variant="success"
          trend={{ value: 8.5, isPositive: true }}
        />
        <StatCard
          title="Processed"
          value="98"
          subtitle="Payslips generated"
          icon={CheckCircle}
          variant="info"
        />
        <StatCard
          title="Pending"
          value="10"
          subtitle="Awaiting approval"
          icon={Clock}
          variant="warning"
        />
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Monthly Payroll Trend */}
        <div className="lg:col-span-2 bg-white rounded-xl border border-slate-200/60 shadow-sm p-5">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-sm font-semibold text-slate-900">Monthly Payroll Trend</h3>
            <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-md bg-emerald-50 text-emerald-700 text-xs font-medium">
              +8.5%
            </span>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={monthlyPayrollData}>
                <defs>
                  <linearGradient id="colorAmount" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#6366f1" stopOpacity={0.1}/>
                    <stop offset="95%" stopColor="#6366f1" stopOpacity={0}/>
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" vertical={false} />
                <XAxis dataKey="month" stroke="#94a3b8" fontSize={12} tickLine={false} axisLine={false} />
                <YAxis
                  stroke="#94a3b8"
                  fontSize={12}
                  tickLine={false}
                  axisLine={false}
                  tickFormatter={(value) => `₹${(value / 100000).toFixed(0)}L`}
                />
                <Tooltip
                  formatter={(value) => [formatCurrency(value as number), 'Payroll']}
                  contentStyle={{
                    backgroundColor: 'white',
                    border: '1px solid #e2e8f0',
                    borderRadius: '8px',
                    boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1)',
                  }}
                />
                <Area
                  type="monotone"
                  dataKey="amount"
                  stroke="#6366f1"
                  strokeWidth={2}
                  fill="url(#colorAmount)"
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Deductions Breakdown */}
        <div className="bg-white rounded-xl border border-slate-200/60 shadow-sm p-5">
          <h3 className="text-sm font-semibold text-slate-900 mb-4">Deductions Breakdown</h3>
          <div className="h-44">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={deductionsData}
                  cx="50%"
                  cy="50%"
                  innerRadius={45}
                  outerRadius={70}
                  paddingAngle={3}
                  dataKey="value"
                >
                  {deductionsData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip
                  formatter={(value) => [formatCurrency(value as number), '']}
                  contentStyle={{
                    backgroundColor: 'white',
                    border: '1px solid #e2e8f0',
                    borderRadius: '8px',
                  }}
                />
              </PieChart>
            </ResponsiveContainer>
          </div>
          <div className="grid grid-cols-2 gap-2 mt-2">
            {deductionsData.map((item) => (
              <div key={item.name} className="flex items-center gap-2">
                <div className="h-2.5 w-2.5 rounded-full" style={{ backgroundColor: item.color }} />
                <span className="text-xs text-slate-600">{item.name}</span>
                <span className="text-xs font-medium text-slate-900 ml-auto">
                  {formatCurrency(item.value)}
                </span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Bottom Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Department Breakdown */}
        <div className="bg-white rounded-xl border border-slate-200/60 shadow-sm p-5">
          <h3 className="text-sm font-semibold text-slate-900 mb-4">Department-wise Payroll</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={departmentData} layout="vertical" barSize={20}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" horizontal={false} />
                <XAxis
                  type="number"
                  stroke="#94a3b8"
                  fontSize={12}
                  tickLine={false}
                  axisLine={false}
                  tickFormatter={(value) => `₹${(value / 100000).toFixed(0)}L`}
                />
                <YAxis
                  type="category"
                  dataKey="department"
                  stroke="#94a3b8"
                  fontSize={12}
                  tickLine={false}
                  axisLine={false}
                  width={75}
                />
                <Tooltip
                  formatter={(value) => [formatCurrency(value as number), 'Payroll']}
                  contentStyle={{
                    backgroundColor: 'white',
                    border: '1px solid #e2e8f0',
                    borderRadius: '8px',
                  }}
                />
                <Bar dataKey="payroll" fill="#6366f1" radius={[0, 4, 4, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Quick Actions */}
        <div className="bg-white rounded-xl border border-slate-200/60 shadow-sm p-5">
          <h3 className="text-sm font-semibold text-slate-900 mb-4">Quick Actions</h3>
          <div className="grid grid-cols-2 gap-3">
            {[
              { label: 'Upload Excel', desc: 'Bulk payroll', href: '/bulk-upload', icon: Upload },
              { label: 'Calculator', desc: 'Quick calc', href: '/calculator', icon: Calculator },
              { label: 'Reports', desc: 'Export data', href: '/reports', icon: FileText },
              { label: 'Settings', desc: 'Configure', href: '/settings', icon: Settings },
            ].map((action) => (
              <a
                key={action.href}
                href={action.href}
                className="flex items-center gap-3 p-3 rounded-lg border border-slate-200 hover:border-slate-300 hover:bg-slate-50 transition-colors group"
              >
                <div className="p-2 rounded-md bg-slate-100 group-hover:bg-slate-200 transition-colors">
                  <action.icon className="h-4 w-4 text-slate-600" />
                </div>
                <div>
                  <p className="text-sm font-medium text-slate-900">{action.label}</p>
                  <p className="text-xs text-slate-500">{action.desc}</p>
                </div>
                <ArrowRight className="h-4 w-4 text-slate-400 ml-auto opacity-0 group-hover:opacity-100 transition-opacity" />
              </a>
            ))}
          </div>

          {/* Statutory Rates */}
          <div className="mt-4 pt-4 border-t border-slate-100">
            <h4 className="text-xs font-semibold text-slate-900 mb-3">Statutory Rates</h4>
            <div className="grid grid-cols-2 gap-x-4 gap-y-2 text-xs">
              <div className="flex justify-between">
                <span className="text-slate-500">PF (Employee)</span>
                <span className="font-medium text-slate-700">12%</span>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-500">PF (Employer)</span>
                <span className="font-medium text-slate-700">12%</span>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-500">ESI (Employee)</span>
                <span className="font-medium text-slate-700">0.75%</span>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-500">ESI (Employer)</span>
                <span className="font-medium text-slate-700">3.25%</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
