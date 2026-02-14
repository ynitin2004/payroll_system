import { Link } from 'react-router-dom';
import {
  IndianRupee,
  Shield,
  Zap,
  FileSpreadsheet,
  Mail,
  Calculator,
  BarChart3,
  CheckCircle,
  ArrowRight,
  Star,
  Clock,
  TrendingUp,
  Sparkles,
  MoveRight,
} from 'lucide-react';
import { Button } from '@/components/ui';

const features = [
  {
    icon: FileSpreadsheet,
    title: 'Bulk Processing',
    description: 'Process payroll for hundreds of employees in under 5 minutes with Excel uploads.',
  },
  {
    icon: Calculator,
    title: 'Smart Calculations',
    description: 'Automated PF, ESI, PT, and TDS calculations compliant with Labour Code 2025.',
  },
  {
    icon: Mail,
    title: 'Instant Payslips',
    description: 'Generate and email professional PDF payslips with a single click.',
  },
  {
    icon: BarChart3,
    title: 'Analytics',
    description: 'Real-time insights and comprehensive compliance reports.',
  },
  {
    icon: Shield,
    title: 'Bank-Grade Security',
    description: 'Enterprise-level encryption for your sensitive payroll data.',
  },
  {
    icon: Zap,
    title: 'Lightning Fast',
    description: '99.9% uptime with blazing fast performance at scale.',
  },
];

const stats = [
  { value: '99.9%', label: 'Accuracy' },
  { value: '<5min', label: 'Processing' },
  { value: '500+', label: 'Companies' },
  { value: '24/7', label: 'Support' },
];

const testimonials = [
  {
    quote: 'Reduced payroll time from 3 days to 15 minutes.',
    author: 'Priya Sharma',
    role: 'HR Director',
    company: 'TechCorp',
  },
  {
    quote: 'Saved us from compliance penalties. Worth every rupee.',
    author: 'Rahul Verma',
    role: 'Finance Head',
    company: 'StartupHub',
  },
  {
    quote: 'Simplified our complex shift calculations effortlessly.',
    author: 'Anita Desai',
    role: 'Operations',
    company: 'ManufactureX',
  },
];


export const Landing = () => {
  return (
    <div className="min-h-screen bg-white">
      {/* Navigation */}
      <nav className="fixed top-0 left-0 right-0 z-[9999] bg-white/80 backdrop-blur-md border-b border-neutral-200/50">
        <div className="max-w-6xl mx-auto px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <Link to="/" className="flex items-center gap-2.5 group">
              <div className="relative flex h-9 w-9 items-center justify-center rounded-lg bg-neutral-900 group-hover:bg-neutral-800 transition-colors">
                <IndianRupee className="h-5 w-5 text-white" strokeWidth={2.5} />
              </div>
              <span className="text-lg font-semibold text-neutral-900">Simplify Payroll</span>
            </Link>

            <div className="flex items-center gap-3">
              <Link to="/login">
                <Button variant="ghost" className="text-neutral-700 hover:text-neutral-900 font-medium">
                  Sign In
                </Button>
              </Link>
              <Link to="/signup">
                <Button className="bg-neutral-900 hover:bg-neutral-800 text-white font-medium shadow-sm">
                  Get Started
                  <ArrowRight className="ml-1.5 h-4 w-4" />
                </Button>
              </Link>
            </div>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="pt-40 pb-32 px-6 lg:px-8">
        <div className="max-w-6xl mx-auto">
          <div className="text-center max-w-4xl mx-auto space-y-12">
            {/* Badge */}
            <div className="flex justify-center">
              <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-neutral-100 border border-neutral-200 text-sm font-medium text-neutral-700">
                <CheckCircle className="h-3.5 w-3.5 text-emerald-600" />
                <span>Labour Code 2025 Compliant</span>
              </div>
            </div>

            {/* Headline */}
            <h1 className="text-5xl sm:text-6xl lg:text-7xl font-bold tracking-tight text-neutral-900 leading-[1.15] px-4">
              Payroll processing
              <br />
              <span className="text-neutral-400">in under 5 minutes</span>
            </h1>

            {/* Subheadline */}
            <p className="text-lg sm:text-xl text-neutral-600 max-w-2xl mx-auto leading-relaxed px-4">
              Automated calculations, instant payslips, and full statutory compliance. 
              Built for Indian businesses.
            </p>

            {/* Social Proof */}
            <div className="flex flex-wrap items-center justify-center gap-8 text-sm text-neutral-600 px-4">
              <div className="flex items-center gap-2">
                <div className="flex -space-x-2">
                  {[1, 2, 3].map((i) => (
                    <div key={i} className="w-8 h-8 rounded-full bg-neutral-200 border-2 border-white" />
                  ))}
                </div>
                <span className="font-medium text-neutral-900">500+</span> companies
              </div>
              <div className="h-4 w-px bg-neutral-300" />
              <div className="flex items-center gap-1.5">
                <Star className="h-4 w-4 text-amber-500 fill-amber-500" />
                <span className="font-medium text-neutral-900">4.9/5</span> rating
              </div>
            </div>
          </div>

          {/* Hero Visual */}
          <div className="mt-32 relative">
            <div className="absolute inset-0 bg-gradient-to-t from-white via-transparent to-transparent z-10 pointer-events-none" />
            
            <div className="relative rounded-2xl border border-neutral-200 shadow-2xl bg-white overflow-hidden">
              {/* Browser Chrome */}
              <div className="flex items-center gap-2 px-4 py-3 bg-neutral-50 border-b border-neutral-200">
                <div className="flex gap-1.5">
                  <div className="w-3 h-3 rounded-full bg-red-400" />
                  <div className="w-3 h-3 rounded-full bg-yellow-400" />
                  <div className="w-3 h-3 rounded-full bg-green-400" />
                </div>
                <div className="flex-1 flex justify-center">
                  <div className="px-4 py-1 rounded-md bg-white border border-neutral-200 text-xs text-neutral-500 max-w-md">
                    simplify-payroll.com/dashboard
                  </div>
                </div>
              </div>

              {/* Dashboard Preview */}
              <div className="p-8 bg-gradient-to-br from-neutral-50 to-white">
                <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                  {/* Salary Breakdown Card */}
                  <div className="lg:col-span-2 p-6 rounded-xl bg-white border border-neutral-200 shadow-sm">
                    <div className="flex items-center justify-between mb-6">
                      <div>
                        <h3 className="text-sm font-semibold text-neutral-900 mb-1">Salary Breakdown</h3>
                        <p className="text-xs text-neutral-500">January 2026</p>
                      </div>
                      <div className="px-3 py-1 rounded-full bg-emerald-50 border border-emerald-200">
                        <span className="text-xs font-semibold text-emerald-700">Processed</span>
                      </div>
                    </div>

                    <div className="space-y-4">
                      <div className="flex items-center justify-between pb-4 border-b border-neutral-100">
                        <span className="text-sm text-neutral-600">Gross Salary</span>
                        <span className="text-2xl font-bold text-neutral-900">₹50,000</span>
                      </div>

                      <div className="space-y-3">
                        {[
                          { label: 'Basic (41%)', amount: '₹20,500' },
                          { label: 'HRA (20.5%)', amount: '₹10,250' },
                          { label: 'Special Allowance', amount: '₹19,250' },
                        ].map((item, idx) => (
                          <div key={idx} className="flex items-center justify-between text-sm">
                            <span className="text-neutral-600">{item.label}</span>
                            <span className="font-medium text-neutral-900">{item.amount}</span>
                          </div>
                        ))}
                      </div>

                      <div className="pt-4 border-t border-neutral-100 space-y-2">
                        <div className="flex items-center justify-between text-sm text-red-600">
                          <span>PF Deduction</span>
                          <span className="font-medium">-₹1,800</span>
                        </div>
                        <div className="flex items-center justify-between text-sm text-red-600">
                          <span>Professional Tax</span>
                          <span className="font-medium">-₹200</span>
                        </div>
                      </div>

                      <div className="pt-4 border-t-2 border-neutral-200 flex items-center justify-between">
                        <span className="font-semibold text-neutral-900">Net Salary</span>
                        <span className="text-3xl font-bold text-emerald-600">₹48,000</span>
                      </div>
                    </div>
                  </div>

                  {/* Stats Cards */}
                  <div className="space-y-4">
                    <div className="p-5 rounded-xl bg-neutral-900 text-white">
                      <TrendingUp className="h-8 w-8 mb-3 opacity-80" />
                      <div className="text-3xl font-bold mb-1">250</div>
                      <div className="text-sm text-neutral-400">Employees Processed</div>
                    </div>
                    <div className="p-5 rounded-xl bg-white border border-neutral-200">
                      <Clock className="h-8 w-8 mb-3 text-neutral-400" />
                      <div className="text-3xl font-bold text-neutral-900 mb-1">4m 32s</div>
                      <div className="text-sm text-neutral-500">Processing Time</div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Stats Bar */}
      <section className="py-20 px-6 lg:px-8 bg-neutral-50 border-y border-neutral-200">
        <div className="max-w-6xl mx-auto">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-8">
            {stats.map((stat, index) => (
              <div key={index} className="text-center">
                <div className="text-4xl font-bold text-neutral-900 mb-1">{stat.value}</div>
                <div className="text-sm text-neutral-600">{stat.label}</div>
              </div>
            ))}
          </div>
        </div>
      </section>


      {/* Features Section */}
      <section className="py-32 px-6 lg:px-8">
        <div className="max-w-6xl mx-auto">
          <div className="text-center max-w-3xl mx-auto mb-20">
            <h2 className="text-5xl lg:text-6xl font-bold tracking-tight text-neutral-900 mb-6">
              Everything you need.
              <br />
              <span className="text-neutral-400">Nothing you don't.</span>
            </h2>
            <p className="text-lg text-neutral-600">
              Powerful features designed specifically for Indian payroll compliance and efficiency.
            </p>
          </div>

          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-10">
            {features.map((feature, index) => (
              <div
                key={index}
                className="group p-8 rounded-2xl border border-neutral-200 hover:border-neutral-900 hover:shadow-lg transition-all duration-300"
              >
                <div className="w-12 h-12 rounded-xl bg-neutral-100 group-hover:bg-neutral-900 flex items-center justify-center mb-6 transition-colors duration-300">
                  <feature.icon className="h-6 w-6 text-neutral-700 group-hover:text-white transition-colors duration-300" strokeWidth={2} />
                </div>
                <h3 className="text-xl font-semibold text-neutral-900 mb-3">{feature.title}</h3>
                <p className="text-neutral-600 leading-relaxed">{feature.description}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Compliance Section */}
      <section className="py-32 px-6 lg:px-8 bg-neutral-900 text-white relative overflow-hidden">
        <div className="absolute inset-0 opacity-10">
          <div className="absolute top-0 left-1/4 w-96 h-96 bg-white rounded-full blur-3xl" />
          <div className="absolute bottom-0 right-1/4 w-96 h-96 bg-white rounded-full blur-3xl" />
        </div>

        <div className="max-w-6xl mx-auto relative">
          <div className="grid lg:grid-cols-2 gap-16 items-center">
            <div>
              <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-white/10 border border-white/20 text-sm font-medium mb-8">
                <Shield className="h-3.5 w-3.5" />
                <span>100% Compliant</span>
              </div>

              <h2 className="text-5xl lg:text-6xl font-bold tracking-tight mb-8 leading-tight">
                Built for Indian
                <br />
                <span className="text-neutral-400">statutory compliance</span>
              </h2>

              <p className="text-lg text-neutral-300 mb-12 leading-relaxed">
                Automatically handles PF, ESI, PT, TDS, and all Labour Code 2025 requirements. 
                Stay compliant without the complexity.
              </p>

              <div className="grid grid-cols-2 gap-6">
                {[
                  { value: '12%', label: 'PF Auto-calculated' },
                  { value: '87A', label: 'Rebate Support' },
                  { value: '100%', label: 'Compliance Rate' },
                  { value: '24/7', label: 'Real-time Updates' },
                ].map((item, idx) => (
                  <div key={idx} className="p-6 rounded-xl bg-white/5 border border-white/10">
                    <div className="text-3xl font-bold mb-2">{item.value}</div>
                    <div className="text-sm text-neutral-400">{item.label}</div>
                  </div>
                ))}
              </div>
            </div>

            <div className="space-y-4">
              {[
                { icon: CheckCircle, text: 'Provident Fund (PF) - 12% Auto-calculated' },
                { icon: CheckCircle, text: 'ESI - 0.75% Employee, 3.25% Employer' },
                { icon: CheckCircle, text: 'Professional Tax - State-wise slabs' },
                { icon: CheckCircle, text: 'TDS - New & Old Regime Support' },
                { icon: CheckCircle, text: 'Gratuity Provisions included' },
                { icon: CheckCircle, text: 'LOP & Attendance Management' },
              ].map((item, idx) => (
                <div
                  key={idx}
                  className="flex items-start gap-4 p-5 rounded-xl bg-white/5 border border-white/10 hover:bg-white/10 transition-colors duration-300"
                >
                  <item.icon className="h-5 w-5 text-emerald-400 shrink-0 mt-0.5" />
                  <span className="text-neutral-200">{item.text}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* Testimonials */}
      <section className="py-32 px-6 lg:px-8">
        <div className="max-w-6xl mx-auto">
          <div className="text-center mb-20">
            <h2 className="text-5xl lg:text-6xl font-bold tracking-tight text-neutral-900 mb-6">
              Trusted by teams
              <br />
              <span className="text-neutral-400">across India</span>
            </h2>
          </div>

          <div className="grid md:grid-cols-3 gap-8">
            {testimonials.map((testimonial, index) => (
              <div
                key={index}
                className="p-8 rounded-2xl bg-neutral-50 border border-neutral-200"
              >
                <div className="flex items-center gap-1 mb-6">
                  {[1, 2, 3, 4, 5].map((i) => (
                    <Star key={i} className="h-4 w-4 text-amber-500 fill-amber-500" />
                  ))}
                </div>
                <p className="text-lg text-neutral-900 font-medium mb-8 leading-relaxed">
                  "{testimonial.quote}"
                </p>
                <div>
                  <p className="font-semibold text-neutral-900">{testimonial.author}</p>
                  <p className="text-sm text-neutral-600">{testimonial.role}</p>
                  <p className="text-sm text-neutral-500 mt-1">{testimonial.company}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-32 px-6 lg:px-8 bg-neutral-50">
        <div className="max-w-4xl mx-auto text-center">
          <h2 className="text-5xl lg:text-6xl font-bold tracking-tight text-neutral-900 mb-6">
            Start processing payroll
            <br />
            <span className="text-neutral-400">in 5 minutes</span>
          </h2>
          <p className="text-xl text-neutral-600 max-w-2xl mx-auto">
            Join 500+ companies already simplifying their payroll with our platform.
          </p>
        </div>
      </section>

      {/* Footer */}
      <footer className="py-16 px-6 lg:px-8 bg-white border-t border-neutral-200">
        <div className="max-w-6xl mx-auto">
          <div className="grid md:grid-cols-4 gap-12 mb-12">
            <div className="md:col-span-2">
              <Link to="/" className="flex items-center gap-2.5 mb-6">
                <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-neutral-900">
                  <IndianRupee className="h-5 w-5 text-white" strokeWidth={2.5} />
                </div>
                <span className="text-lg font-semibold text-neutral-900">Simplify Payroll</span>
              </Link>
              <p className="text-neutral-600 leading-relaxed mb-6 max-w-sm">
                Complete payroll management solution designed for Indian businesses. 
                Stay compliant, save time, automate everything.
              </p>
              <div className="flex items-center gap-2 text-sm">
                <CheckCircle className="h-4 w-4 text-emerald-600" />
                <span className="text-neutral-600">Labour Code 2025 Compliant</span>
              </div>
            </div>

            <div>
              <h4 className="font-semibold text-neutral-900 mb-4">Product</h4>
              <ul className="space-y-3 text-neutral-600">
                <li><Link to="/signup" className="hover:text-neutral-900 transition-colors">Get Started</Link></li>
                <li><a href="#features" className="hover:text-neutral-900 transition-colors">Features</a></li>
                <li><a href="#pricing" className="hover:text-neutral-900 transition-colors">Pricing</a></li>
                <li><a href="#docs" className="hover:text-neutral-900 transition-colors">Documentation</a></li>
              </ul>
            </div>

            <div>
              <h4 className="font-semibold text-neutral-900 mb-4">Company</h4>
              <ul className="space-y-3 text-neutral-600">
                <li><a href="#about" className="hover:text-neutral-900 transition-colors">About</a></li>
                <li><a href="#contact" className="hover:text-neutral-900 transition-colors">Contact</a></li>
                <li><a href="#privacy" className="hover:text-neutral-900 transition-colors">Privacy</a></li>
                <li><a href="#terms" className="hover:text-neutral-900 transition-colors">Terms</a></li>
              </ul>
            </div>
          </div>

          <div className="pt-8 border-t border-neutral-200 flex flex-col md:flex-row items-center justify-between gap-4 text-sm text-neutral-600">
            <p>© 2026 Simplify Payroll. All rights reserved.</p>
            <div className="flex items-center gap-6">
              <a href="#privacy" className="hover:text-neutral-900 transition-colors">Privacy</a>
              <a href="#terms" className="hover:text-neutral-900 transition-colors">Terms</a>
              <a href="#security" className="hover:text-neutral-900 transition-colors">Security</a>
            </div>
          </div>
        </div>
      </footer>
    </div>
  );
};
