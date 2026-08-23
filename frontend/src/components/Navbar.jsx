import React from 'react';
import { 
  LayoutDashboard, 
  Search, 
  FileCheck, 
  Database, 
  FileText, 
  BookOpen, 
  Activity, 
  Bell 
} from 'lucide-react';
import Logo from './Logo';

export default function Navbar({ activeTab, setActiveTab, healthData }) {
  const NAV_ITEMS = [
    { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
    { id: 'analysis', label: 'Analyze image', icon: Search },
    { id: 'evidence', label: 'Evidence', icon: FileCheck },
    { id: 'database', label: 'Camera database', icon: Database },
    { id: 'reports', label: 'Reports', icon: FileText },
    { id: 'methodology', label: 'Methodology', icon: BookOpen },
  ];

  return (
    <header className="sticky top-0 z-40 max-w-7xl mx-auto w-full px-4 sm:px-6 pt-4 pb-2">
      <div className="bg-white/90 backdrop-blur-md border border-slate-200/80 rounded-full px-4 sm:px-6 py-2.5 shadow-forensic flex items-center justify-between gap-4">
        
        {/* LOGO BRANDING */}
        <button
          onClick={() => setActiveTab('dashboard')}
          className="flex items-center gap-3 text-left group focus:outline-none"
        >
          <Logo className="w-9 h-9" showText={true} />
        </button>

        {/* CENTER PILL NAV TABS */}
        <nav className="hidden lg:flex items-center gap-1 bg-slate-100/80 p-1 rounded-full border border-slate-200/60 font-mono-tag">
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            const isActive = activeTab === item.id || (activeTab === 'analysis' && item.id === 'dashboard');
            return (
              <button
                key={item.id}
                onClick={() => setActiveTab(item.id)}
                className={`flex items-center gap-1.5 px-3.5 py-1.5 rounded-full text-xs font-semibold transition-all ${
                  isActive
                    ? 'bg-white text-blue-600 shadow-sm border border-slate-200/60 font-bold'
                    : 'text-slate-600 hover:text-slate-900 hover:bg-slate-200/50'
                }`}
              >
                <Icon className={`w-3.5 h-3.5 ${isActive ? 'text-blue-600' : 'text-slate-400'}`} />
                <span>{item.label}</span>
              </button>
            );
          })}
        </nav>

        {/* RIGHT SYSTEM BADGE & USER AVATAR */}
        <div className="flex items-center gap-3">
          
          {/* AI ENGINE STATUS BADGE */}
          <div className="flex items-center gap-2 px-3 py-1 bg-emerald-50 border border-emerald-200/80 rounded-full text-xs font-mono-tag font-bold text-emerald-700">
            <span className="relative flex h-2 w-2">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
              <span className="relative inline-flex rounded-full h-2 w-2 bg-emerald-500"></span>
            </span>
            <span className="hidden sm:inline">AI ENGINE ONLINE</span>
          </div>

          <button className="p-2 text-slate-400 hover:text-slate-600 rounded-full hover:bg-slate-100 transition-colors">
            <Bell className="w-4 h-4" />
          </button>

          {/* USER AVATAR */}
          <div className="w-8 h-8 rounded-full bg-slate-900 text-white font-mono-tag font-bold text-xs flex items-center justify-center shadow-sm">
            AF
          </div>
        </div>

      </div>

      {/* MOBILE NAV TABS SCROLLABLE BAR */}
      <div className="flex lg:hidden overflow-x-auto gap-2 py-2.5 px-2 scrollbar-none font-mono-tag text-xs">
        {NAV_ITEMS.map((item) => {
          const Icon = item.icon;
          const isActive = activeTab === item.id;
          return (
            <button
              key={item.id}
              onClick={() => setActiveTab(item.id)}
              className={`flex items-center gap-1.5 px-3 py-1.5 rounded-full whitespace-nowrap border shrink-0 ${
                isActive
                  ? 'bg-blue-600 text-white border-blue-600 font-bold'
                  : 'bg-white text-slate-600 border-slate-200'
              }`}
            >
              <Icon className="w-3.5 h-3.5" />
              <span>{item.label}</span>
            </button>
          );
        })}
      </div>

    </header>
  );
}
