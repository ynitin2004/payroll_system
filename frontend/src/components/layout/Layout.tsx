import { Outlet } from 'react-router-dom';
import { Sidebar } from './Sidebar';
import { Header } from './Header';
import { useSidebar } from '@/contexts/SidebarContext';
import { cn } from '@/lib/utils';

export const Layout = () => {
  const { collapsed } = useSidebar();
  
  return (
    <div className="min-h-screen bg-slate-50 flex">
      <Sidebar />
      {/* Spacer div to push content - matches sidebar width */}
      <div className={cn(
        'shrink-0 transition-all duration-300',
        collapsed ? 'w-[72px]' : 'w-60'
      )} />
      {/* Main content area */}
      <div className="flex-1 min-w-0">
        <Header />
        <main className="p-6">
          <Outlet />
        </main>
      </div>
    </div>
  );
};
