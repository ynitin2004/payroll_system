import { FileText, Download, Calendar, Filter } from 'lucide-react';
import {
  Card,
  CardHeader,
  CardTitle,
  CardDescription,
  CardContent,
  Button,
  Select,
  Badge,
} from '@/components/ui';
import { MONTHS } from '@/lib/utils';

export const Reports = () => {
  const currentMonth = new Date().getMonth() + 1;
  const currentYear = new Date().getFullYear();

  const reports = [
    {
      title: 'Salary Register',
      description: 'Complete monthly salary register with all employee details',
      icon: FileText,
      formats: ['Excel', 'PDF'],
      color: 'indigo',
    },
    {
      title: 'PF ECR Report',
      description: 'Electronic Challan cum Return for EPFO submission',
      icon: FileText,
      formats: ['Text', 'Excel'],
      color: 'emerald',
    },
    {
      title: 'ESI Return',
      description: 'ESI contribution statement for ESIC submission',
      icon: FileText,
      formats: ['Excel'],
      color: 'purple',
    },
    {
      title: 'Professional Tax Return',
      description: 'State-wise PT return for submission',
      icon: FileText,
      formats: ['Excel', 'PDF'],
      color: 'amber',
    },
    {
      title: 'Form 16',
      description: 'TDS certificate for employees',
      icon: FileText,
      formats: ['PDF'],
      color: 'blue',
    },
    {
      title: 'Bank Transfer File',
      description: 'NEFT/HDFC format for salary transfer',
      icon: FileText,
      formats: ['Text', 'Excel'],
      color: 'teal',
    },
  ];

  return (
    <div className="space-y-6 animate-fadeIn">
      {/* Page Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Reports & Exports</h1>
          <p className="text-gray-500">
            Generate and download statutory reports and payroll exports
          </p>
        </div>
      </div>

      {/* Filters */}
      <Card variant="bordered">
        <CardContent className="py-4">
          <div className="flex flex-wrap items-end gap-4">
            <Select
              label="Month"
              defaultValue={currentMonth}
              options={MONTHS.map((m) => ({ value: m.value, label: m.label }))}
              className="w-40"
            />
            <Select
              label="Year"
              defaultValue={currentYear}
              options={[
                { value: 2025, label: '2025' },
                { value: 2026, label: '2026' },
              ]}
              className="w-32"
            />
            <Button variant="outline" leftIcon={<Filter className="h-4 w-4" />}>
              Apply Filter
            </Button>
          </div>
        </CardContent>
      </Card>

      {/* Reports Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {reports.map((report) => (
          <Card key={report.title} variant="bordered" className="hover:shadow-md transition-shadow">
            <CardHeader>
              <div className="flex items-start justify-between">
                <div className={`rounded-lg bg-${report.color}-100 p-3`}>
                  <report.icon className={`h-6 w-6 text-${report.color}-600`} />
                </div>
                <div className="flex gap-1">
                  {report.formats.map((format) => (
                    <Badge key={format} variant="default">
                      {format}
                    </Badge>
                  ))}
                </div>
              </div>
              <CardTitle className="mt-4">{report.title}</CardTitle>
              <CardDescription>{report.description}</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="flex gap-2">
                {report.formats.map((format) => (
                  <Button
                    key={format}
                    variant="outline"
                    size="sm"
                    className="flex-1"
                    leftIcon={<Download className="h-4 w-4" />}
                  >
                    {format}
                  </Button>
                ))}
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Recent Downloads */}
      <Card variant="bordered">
        <CardHeader>
          <CardTitle>Recent Downloads</CardTitle>
          <CardDescription>Your recent report downloads</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="text-center py-8 text-gray-500">
            <Calendar className="h-12 w-12 mx-auto text-gray-300 mb-3" />
            <p>No recent downloads</p>
            <p className="text-sm">Generated reports will appear here</p>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};
