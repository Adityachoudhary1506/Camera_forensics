import React from 'react';
import { 
  Scan, 
  LayoutDashboard, 
  Search, 
  FolderArchive, 
  Database, 
  FileText, 
  FlaskConical, 
  Bell 
} from 'lucide-react';

export default function Navbar({ activeTab, setActiveTab, healthData }) {
  const navItems = [
    { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
    { id: 'analysis', label: 'Analyze image', icon: Search },
    { id: 'evidence', label: 'Evidence', icon: FolderArchive },
    { id: 'database', label: 'Camera database', icon: Database },
    { id: 'reports', label: 'Reports', icon: FileText },
    { id: 'methodology', label: 'Methodology', icon: FlaskConical },
  ];

  return (
    <header className="sticky top-4 z-50 max-w-7xl mx-auto px-4 sm:px-6 mb-8">
      <div className="bg-white/95 backdrop-blur-md border border-slate-200/80 rounded-2xl px-5 py-3 shadow-header flex items-center justify-between gap-4">
        
        {/* LOGO AREA */}
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-blue-600 to-cyan-500 flex items-center justify-center text-white shadow-md shadow-blue-500/20">
            <Scan className="w-5 h-5 stroke-[2.5]" />
          </div>
          <div>
            <div className="flex items-center gap-1.5">
              <span className="font-extrabold text-base tracking-tight text-slate-900 font-heading">
                CameraForensics
              </span>
            </div>
            <p className="text-[10px] font-mono-tag tracking-wider text-slate-400 font-medium uppercase">
              A1 LAN
            </p>
          </div>
        </div>

        {/* FLOATING NAVIGATION PILL TABS */}
        <nav className="hidden md:flex items-center bg-slate-100/80 border border-slate-200/60 p-1 rounded-xl">
          {navItems.map((item) => {
            const Icon = item.icon;
            const isActive = activeTab === item.id;
            return (
              <button
                key={item.id}
                onClick={() => setActiveTab(item.id)}
                className={`flex items-center gap-2 px-3.5 py-1.5 rounded-lg text-xs font-semibold transition-all duration-200 ${
                  isActive
                    ? 'bg-white text-blue-600 shadow-sm border border-slate-200/80'
                    : 'text-slate-600 hover:text-slate-900 hover:bg-slate-200/50'
                }`}
              >
                <Icon className={`w-3.5 h-3.5 ${isActive ? 'text-blue-600' : 'text-slate-400'}`} />
                {item.label}
              </button>
            );
          })}
        </nav>

        {/* RIGHT STATUS & PROFILE AREA */}
        <div className="flex items-center gap-4">
          
          {/* AI ENGINE ONLINE STATUS */}
          <div className="flex items-center gap-2 px-3 py-1.5 bg-emerald-50 border border-emerald-200/60 rounded-full text-emerald-700 text-xs font-mono-tag font-semibold">
            <span className="relative flex h-2 w-2">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
              <span className="relative inline-flex rounded-full h-2 w-2 bg-emerald-500"></span>
            </span>
            <span>AI engine online</span>
          </div>

          {/* NOTIFICATION BELL */}
          <button className="relative p-2 text-slate-500 hover:text-slate-900 hover:bg-slate-100 rounded-full transition-colors">
            <Bell className="w-4 h-4" />
            <span className="absolute top-1.5 right-1.5 w-2 h-2 bg-rose-500 rounded-full ring-2 ring-white"></span>
          </button>

          {/* USER PROFILE BADGE */}
          <div className="w-8 h-8 rounded-full bg-slate-200 border border-slate-300 flex items-center justify-center text-xs font-bold text-slate-700 font-mono-tag">
            NL
          </div>
        </div>

      </div>
    </header>
  );
}
