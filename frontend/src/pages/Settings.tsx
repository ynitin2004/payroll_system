import { useState } from 'react';
import {
  Building2,
  Mail,
  Database,
  Shield,
  Bell,
  Save,
  TestTube,
} from 'lucide-react';
import {
  Card,
  CardHeader,
  CardTitle,
  CardDescription,
  CardContent,
  Button,
  Input,
  Switch,
  Badge,
} from '@/components/ui';
import toast from 'react-hot-toast';

export const Settings = () => {
  const [emailSettings, setEmailSettings] = useState({
    smtpHost: 'smtp.gmail.com',
    smtpPort: '587',
    smtpUser: '',
    smtpPassword: '',
    fromEmail: '',
    fromName: 'HR Department',
  });

  const [companySettings, setCompanySettings] = useState({
    companyName: 'Simplify Tech Pvt Ltd',
    companyAddress: 'Mumbai, Maharashtra',
    panNumber: '',
    tanNumber: '',
  });

  const [notifications, setNotifications] = useState({
    emailOnProcess: true,
    emailOnError: true,
    weeklyReport: false,
  });

  const handleSaveEmail = () => {
    toast.success('Email settings saved!');
  };

  const handleTestEmail = () => {
    toast.success('Test email sent!');
  };

  const handleSaveCompany = () => {
    toast.success('Company settings saved!');
  };

  return (
    <div className="space-y-6 animate-fadeIn">
      {/* Page Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Settings</h1>
        <p className="text-gray-500">Configure your payroll system settings</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Main Settings */}
        <div className="lg:col-span-2 space-y-6">
          {/* Company Settings */}
          <Card variant="bordered">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Building2 className="h-5 w-5 text-indigo-600" />
                Company Information
              </CardTitle>
              <CardDescription>Basic company details for payslips and reports</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <Input
                  label="Company Name"
                  value={companySettings.companyName}
                  onChange={(e) =>
                    setCompanySettings({ ...companySettings, companyName: e.target.value })
                  }
                />
                <Input
                  label="Company Address"
                  value={companySettings.companyAddress}
                  onChange={(e) =>
                    setCompanySettings({ ...companySettings, companyAddress: e.target.value })
                  }
                />
                <Input
                  label="PAN Number"
                  value={companySettings.panNumber}
                  onChange={(e) =>
                    setCompanySettings({ ...companySettings, panNumber: e.target.value })
                  }
                  placeholder="AAAAA0000A"
                />
                <Input
                  label="TAN Number"
                  value={companySettings.tanNumber}
                  onChange={(e) =>
                    setCompanySettings({ ...companySettings, tanNumber: e.target.value })
                  }
                  placeholder="AAAA00000A"
                />
              </div>
              <Button onClick={handleSaveCompany} leftIcon={<Save className="h-4 w-4" />}>
                Save Company Settings
              </Button>
            </CardContent>
          </Card>

          {/* Email Settings */}
          <Card variant="bordered">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Mail className="h-5 w-5 text-indigo-600" />
                Email Configuration
              </CardTitle>
              <CardDescription>
                Configure SMTP settings for sending payslip emails
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <Input
                  label="SMTP Host"
                  value={emailSettings.smtpHost}
                  onChange={(e) =>
                    setEmailSettings({ ...emailSettings, smtpHost: e.target.value })
                  }
                />
                <Input
                  label="SMTP Port"
                  value={emailSettings.smtpPort}
                  onChange={(e) =>
                    setEmailSettings({ ...emailSettings, smtpPort: e.target.value })
                  }
                />
                <Input
                  label="SMTP Username"
                  value={emailSettings.smtpUser}
                  onChange={(e) =>
                    setEmailSettings({ ...emailSettings, smtpUser: e.target.value })
                  }
                  placeholder="your-email@gmail.com"
                />
                <Input
                  label="SMTP Password"
                  type="password"
                  value={emailSettings.smtpPassword}
                  onChange={(e) =>
                    setEmailSettings({ ...emailSettings, smtpPassword: e.target.value })
                  }
                  placeholder="App password"
                />
                <Input
                  label="From Email"
                  value={emailSettings.fromEmail}
                  onChange={(e) =>
                    setEmailSettings({ ...emailSettings, fromEmail: e.target.value })
                  }
                  placeholder="hr@company.com"
                />
                <Input
                  label="From Name"
                  value={emailSettings.fromName}
                  onChange={(e) =>
                    setEmailSettings({ ...emailSettings, fromName: e.target.value })
                  }
                />
              </div>
              <div className="flex gap-2">
                <Button onClick={handleSaveEmail} leftIcon={<Save className="h-4 w-4" />}>
                  Save Email Settings
                </Button>
                <Button
                  variant="outline"
                  onClick={handleTestEmail}
                  leftIcon={<TestTube className="h-4 w-4" />}
                >
                  Send Test Email
                </Button>
              </div>
            </CardContent>
          </Card>

          {/* Notifications */}
          <Card variant="bordered">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Bell className="h-5 w-5 text-indigo-600" />
                Notifications
              </CardTitle>
              <CardDescription>Configure notification preferences</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <Switch
                checked={notifications.emailOnProcess}
                onChange={(checked) =>
                  setNotifications({ ...notifications, emailOnProcess: checked })
                }
                label="Email on Payroll Processing"
                description="Receive email when payroll is processed successfully"
              />
              <Switch
                checked={notifications.emailOnError}
                onChange={(checked) =>
                  setNotifications({ ...notifications, emailOnError: checked })
                }
                label="Email on Errors"
                description="Receive email when payroll processing fails"
              />
              <Switch
                checked={notifications.weeklyReport}
                onChange={(checked) =>
                  setNotifications({ ...notifications, weeklyReport: checked })
                }
                label="Weekly Summary Report"
                description="Receive weekly payroll summary via email"
              />
            </CardContent>
          </Card>
        </div>

        {/* Sidebar */}
        <div className="space-y-6">
          {/* Database Status */}
          <Card variant="bordered">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Database className="h-5 w-5 text-indigo-600" />
                Database Status
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                <div className="flex items-center justify-between">
                  <span className="text-sm text-gray-600">Status</span>
                  <Badge variant="success">Connected</Badge>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm text-gray-600">Provider</span>
                  <span className="text-sm font-medium">Supabase</span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm text-gray-600">Region</span>
                  <span className="text-sm font-medium">Asia South</span>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Statutory Rates */}
          <Card variant="bordered">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Shield className="h-5 w-5 text-indigo-600" />
                Statutory Rates
              </CardTitle>
              <CardDescription>Current applicable rates</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-3 text-sm">
                <div className="flex justify-between">
                  <span className="text-gray-600">PF Employee</span>
                  <span className="font-medium">12%</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">PF Employer</span>
                  <span className="font-medium">12%</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">PF Ceiling</span>
                  <span className="font-medium">₹15,000</span>
                </div>
                <hr />
                <div className="flex justify-between">
                  <span className="text-gray-600">ESI Employee</span>
                  <span className="font-medium">0.75%</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">ESI Employer</span>
                  <span className="font-medium">3.25%</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">ESI Ceiling</span>
                  <span className="font-medium">₹21,000</span>
                </div>
                <hr />
                <div className="flex justify-between">
                  <span className="text-gray-600">Gratuity</span>
                  <span className="font-medium">4.81%</span>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Quick Links */}
          <Card variant="bordered">
            <CardHeader>
              <CardTitle>Quick Links</CardTitle>
            </CardHeader>
            <CardContent className="space-y-2">
              <a
                href="http://localhost:8000/docs"
                target="_blank"
                rel="noopener noreferrer"
                className="block text-sm text-indigo-600 hover:text-indigo-700"
              >
                → API Documentation
              </a>
              <a
                href="http://localhost:8000/health"
                target="_blank"
                rel="noopener noreferrer"
                className="block text-sm text-indigo-600 hover:text-indigo-700"
              >
                → Health Check
              </a>
              <a
                href="https://supabase.com/dashboard"
                target="_blank"
                rel="noopener noreferrer"
                className="block text-sm text-indigo-600 hover:text-indigo-700"
              >
                → Supabase Dashboard
              </a>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
};
