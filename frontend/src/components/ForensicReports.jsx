import React from 'react';
import { FileText, Download, Printer } from 'lucide-react';

export default function ForensicReports({ recentAnalyses }) {
  return (
    <div className="space-y-6 animate-fade-in">
      <div className="bg-white border border-slate-200/80 rounded-3xl p-6 lg:p-8 shadow-forensic">
        <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-4 border-b border-slate-100 pb-6 mb-6">
          <div>
            <span className="text-[10px] font-mono-tag font-bold tracking-wider text-slate-400 uppercase">
              ASHWATHAMA CASE RECORD AUDIT
            </span>
            <h2 className="text-xl font-bold text-slate-900 font-heading tracking-tight flex items-center gap-2">
              <FileText className="w-5 h-5 text-blue-600" />
              Ashwathama Forensic AI Reports
            </h2>
            <p className="text-xs text-slate-500 mt-1">Chain of custody & evidence attribution record history</p>
          </div>

          <button
            onClick={() => window.print()}
            className="flex items-center gap-2 text-xs font-semibold bg-blue-50 text-blue-600 border border-blue-200 hover:bg-blue-100 px-4 py-2 rounded-xl transition-all shadow-sm"
          >
            <Printer className="w-4 h-4" />
            Print Case Records
          </button>
        </div>

        {recentAnalyses.length === 0 ? (
          <div className="text-center py-16 text-slate-400 space-y-3">
            <FileText className="w-12 h-12 mx-auto text-slate-300" />
            <h3 className="text-sm font-bold font-mono-tag text-slate-700">NO FORENSIC REPORTS LOGGED</h3>
            <p className="text-xs max-w-sm mx-auto text-slate-500">Run evidence analysis on the Dashboard tab to generate verified attribution reports.</p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs font-mono-tag border-collapse">
              <thead>
                <tr className="border-b border-slate-200 text-slate-400 uppercase text-[10px]">
                  <th className="py-3 px-4">Evidence File</th>
                  <th className="py-3 px-4">Manufacturer</th>
                  <th className="py-3 px-4">Attributed Model</th>
                  <th className="py-3 px-4">Confidence</th>
                  <th className="py-3 px-4">Noise SNR</th>
                  <th className="py-3 px-4 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 text-slate-700">
                {recentAnalyses.map((rec, idx) => (
                  <tr key={idx} className="hover:bg-slate-50 transition-colors">
                    <td className="py-3.5 px-4 font-semibold text-slate-900">{rec.filename}</td>
                    <td className="py-3.5 px-4">
                      <span className="px-2 py-0.5 rounded bg-blue-50 text-blue-700 border border-blue-100 text-[10px] font-bold">
                        {rec.manufacturer}
                      </span>
                    </td>
                    <td className="py-3.5 px-4 font-bold text-slate-900 font-heading">{rec.camera_model || rec.camera}</td>
                    <td className="py-3.5 px-4 font-bold text-emerald-600">{rec.confidence.toFixed(4)}%</td>
                    <td className="py-3.5 px-4 text-slate-500">{rec.noise_analysis?.snr_db ? `${rec.noise_analysis.snr_db} dB` : 'N/A'}</td>
                    <td className="py-3.5 px-4 text-right">
                      <button
                        onClick={() => {
                          const blob = new Blob([JSON.stringify(rec, null, 2)], { type: 'application/json' });
                          const url = URL.createObjectURL(blob);
                          const a = document.createElement('a');
                          a.href = url;
                          a.download = `Ashwathama_Report_${rec.camera_model || rec.camera}.json`;
                          a.click();
                        }}
                        className="text-blue-600 hover:text-blue-800 text-[11px] font-semibold underline flex items-center gap-1 justify-end"
                      >
                        <Download className="w-3.5 h-3.5" />
                        JSON
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
