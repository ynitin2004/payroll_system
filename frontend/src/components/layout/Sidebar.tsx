import { NavLink, useLocation } from 'react-router-dom';
import { cn } from '@/lib/utils';
import { useSidebar } from '@/contexts/SidebarContext';
import { useAuth } from '@/contexts/useAuth';
import { supabase } from '@/lib/supabase';
import {
  LayoutDashboard,
  Upload,
  Calculator,
  FileText,
  Settings,
  ChevronLeft,
  ChevronRight,
  IndianRupee,
  LogOut,
} from 'lucide-react';

interface NavItem {
  label: string;
  href: string;
  icon: React.ElementType;
}

const navItems: NavItem[] = [
  { label: 'Dashboard', href: '/dashboard', icon: LayoutDashboard },
  { label: 'Bulk Upload', href: '/bulk-upload', icon: Upload },
  { label: 'Calculator', href: '/calculator', icon: Calculator },
  { label: 'Reports', href: '/reports', icon: FileText },
  { label: 'Settings', href: '/settings', icon: Settings },
];

export const Sidebar = () => {
  const { collapsed, toggleCollapsed } = useSidebar();
  const location = useLocation();
  const { user } = useAuth();

  const handleLogout = () => {
    console.log('Logout clicked!');
    // Clear everything first
    localStorage.clear();
    sessionStorage.clear();
    // Sign out from Supabase (don't wait)
    supabase.auth.signOut().catch(console.error);
    // Force redirect immediately
    setTimeout(() => {
      window.location.href = '/';
    }, 100);
  };

  return (
    <aside
      className={cn(
        'fixed left-0 top-0 z-50 h-screen bg-white border-r border-slate-200 transition-all duration-300 flex flex-col',
        collapsed ? 'w-[72px]' : 'w-60'
      )}
    >
      {/* Logo */}
      <div className="flex h-16 items-center justify-between px-4 border-b border-slate-100 shrink-0">
        <div className="flex items-center gap-2.5">
          <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-slate-900">
            <IndianRupee className="h-4.5 w-4.5 text-white" />
          </div>
          {!collapsed && (
            <span className="text-base font-semibold text-slate-900">Simplify</span>
          )}
        </div>
        <button
          onClick={toggleCollapsed}
          className="rounded-md p-1.5 text-slate-400 hover:bg-slate-100 hover:text-slate-600 transition-colors"
        >
          {collapsed ? <ChevronRight className="h-4 w-4" /> : <ChevronLeft className="h-4 w-4" />}
        </button>
      </div>

      {/* Navigation */}
      <nav className="flex flex-col gap-1 p-3 flex-1 overflow-y-auto">
        {navItems.map((item) => {
          const isActive = location.pathname === item.href || 
                          (item.href === '/dashboard' && location.pathname === '/');
          return (
            <NavLink
              key={item.href}
              to={item.href}
              className={cn(
                'group flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition-colors',
                isActive
                  ? 'bg-slate-900 text-white'
                  : 'text-slate-600 hover:bg-slate-100 hover:text-slate-900'
              )}
            >
              <item.icon className="h-[18px] w-[18px] shrink-0" />
              {!collapsed && <span>{item.label}</span>}
            </NavLink>
          );
        })}
      </nav>

      {/* Bottom Section - Fixed */}
      <div className="border-t border-slate-100 p-3 space-y-1 shrink-0 bg-white">
        {/* User Email */}
        {!collapsed && user && (
          <div className="px-3 py-2 mb-1">
            <p className="text-xs text-slate-400 truncate">{user.email}</p>
          </div>
        )}
        
        <button
          type="button"
          onClick={() => handleLogout()}
          className="w-full flex items-center justify-start gap-3 rounded-lg px-3 py-2.5 text-sm font-medium text-red-600 hover:bg-red-50 active:bg-red-100 transition-colors cursor-pointer select-none"
          style={{ pointerEvents: 'auto' }}
        >
          <LogOut className="h-[18px] w-[18px] shrink-0" />
          {!collapsed && <span>Logout</span>}
        </button>
      </div>
    </aside>
  );
};
