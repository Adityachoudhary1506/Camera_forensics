import React, { useState, useEffect } from 'react';
import Navbar from './components/Navbar';
import Dashboard from './components/Dashboard';
import ForensicReports from './components/ForensicReports';
import ModelIntelligence from './components/ModelIntelligence';
import StartupSplash from './components/StartupSplash';

export default function App() {
  const [showSplash, setShowSplash] = useState(true);
  const [activeTab, setActiveTab] = useState('dashboard');
  const [healthData, setHealthData] = useState(null);
  const [recentAnalyses, setRecentAnalyses] = useState([]);

  useEffect(() => {
    fetchHealth();
  }, []);

  const fetchHealth = async () => {
    try {
      const apiBase = import.meta.env.VITE_API_URL || '';
      const res = await fetch(`${apiBase}/api/health`);
      if (res.ok) {
        const text = await res.text();
        try {
          const data = JSON.parse(text);
          setHealthData(data);
        } catch (e) {
          console.warn('Health check returned non-JSON response');
        }
      }
    } catch (e) {
      console.error('Health check failed:', e);
    }
  };

  const handleAddAnalysis = (newResult) => {
    setRecentAnalyses((prev) => [newResult, ...prev]);
  };

  return (
    <div className="min-h-screen bg-[#f3f7fa] text-slate-900 flex flex-col font-sans relative">
      
      {/* STARTUP SPLASH SCREEN OVERLAY */}
      {showSplash && (
        <StartupSplash onComplete={() => setShowSplash(false)} />
      )}

      {/* HEADER NAVBAR */}
      <Navbar
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        healthData={healthData}
      />

      {/* MAIN CONTENT AREA */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 mb-12 space-y-6">
        {(activeTab === 'dashboard' || activeTab === 'analysis') && (
          <Dashboard
            healthData={healthData}
            recentAnalyses={recentAnalyses}
            onAddAnalysis={handleAddAnalysis}
            setActiveTab={setActiveTab}
          />
        )}

        {(activeTab === 'reports' || activeTab === 'evidence') && (
          <ForensicReports recentAnalyses={recentAnalyses} />
        )}

        {(activeTab === 'intelligence' || activeTab === 'database' || activeTab === 'methodology') && (
          <ModelIntelligence />
        )}
      </main>

      {/* FOOTER */}
      <footer className="border-t border-slate-200/80 bg-white py-6 px-4 text-center text-xs text-slate-500 font-mono-tag">
        <div className="max-w-7xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-2">
          <span>Ashwathama Forensic AI — Digital Image & Camera Forensics</span>
          <span>EfficientNet-B0 PyTorch Engine (16 Classes)</span>
        </div>
      </footer>

    </div>
  );
}
