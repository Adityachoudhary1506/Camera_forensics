import React, { useEffect, useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { ShieldAlert, Cpu, Search, Activity, Lock, Binary } from 'lucide-react';

const SCAN_STEPS = [
  "INITIALIZING EVIDENCE ENGINE",
  "EXTRACTING PIXEL FEATURES",
  "ANALYZING NOISE RESIDUAL",
  "ANALYZING IMAGING PIPELINE",
  "RUNNING CAMERA CLASSIFIER",
  "GENERATING ATTRIBUTION REPORT"
];

export default function ScanningModal({ isOpen }) {
  const [currentStepIndex, setCurrentStepIndex] = useState(0);

  useEffect(() => {
    if (!isOpen) {
      setCurrentStepIndex(0);
      return;
    }

    const interval = setInterval(() => {
      setCurrentStepIndex((prev) => (prev < SCAN_STEPS.length - 1 ? prev + 1 : prev));
    }, 450);

    return () => clearInterval(interval);
  }, [isOpen]);

  if (!isOpen) return null;

  const progressPercent = Math.round(((currentStepIndex + 1) / SCAN_STEPS.length) * 100);

  return (
    <AnimatePresence>
      <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/85 backdrop-blur-md">
        <motion.div
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          exit={{ opacity: 0, scale: 0.95 }}
          className="relative w-full max-w-lg bg-[#0d1322] border border-cyan-500/40 rounded-2xl p-8 shadow-2xl shadow-cyan-500/10 overflow-hidden"
        >
          {/* BACKGROUND SCAN LINES */}
          <div className="absolute inset-0 bg-[linear-gradient(to_bottom,transparent_0%,rgba(6,182,212,0.05)_50%,transparent_100%)] pointer-events-none animate-pulse"></div>

          {/* TOP ACCENT BADGE */}
          <div className="flex items-center justify-between border-b border-slate-800 pb-4 mb-6">
            <div className="flex items-center gap-2">
              <div className="p-2 rounded-lg bg-cyan-500/10 border border-cyan-500/30 text-cyan-400">
                <Activity className="w-5 h-5 animate-spin" />
              </div>
              <div>
                <h3 className="text-sm font-bold tracking-wider text-white uppercase font-mono">
                  ACTIVE FORENSIC SCAN
                </h3>
                <p className="text-[11px] text-slate-400">Metadata-Independent Visual Attribution</p>
              </div>
            </div>
            <span className="font-mono text-xs font-bold text-cyan-400 bg-cyan-500/10 px-2.5 py-1 rounded border border-cyan-500/30">
              {progressPercent}%
            </span>
          </div>

          {/* RADIAL SCAN GRAPHIC */}
          <div className="relative flex flex-col items-center justify-center my-6">
            <div className="relative w-28 h-28 flex items-center justify-center">
              {/* Outer rotating ring */}
              <div className="absolute inset-0 border-2 border-dashed border-cyan-500/30 rounded-full animate-[spin_8s_linear_infinite]"></div>
              {/* Inner glowing pulse */}
              <div className="absolute inset-2 border border-blue-500/40 rounded-full animate-ping opacity-25"></div>
              {/* Core Icon */}
              <div className="w-16 h-16 rounded-full bg-gradient-to-br from-cyan-500/20 to-blue-600/20 border border-cyan-400/50 flex items-center justify-center shadow-lg shadow-cyan-500/20">
                <Binary className="w-8 h-8 text-cyan-400 animate-pulse" />
              </div>
            </div>

            {/* SCANNING PROGRESS BAR */}
            <div className="w-full bg-slate-900 h-2 rounded-full mt-6 overflow-hidden border border-slate-800">
              <motion.div
                className="h-full bg-gradient-to-r from-cyan-500 via-blue-500 to-indigo-500 shadow-sm"
                animate={{ width: `${progressPercent}%` }}
                transition={{ duration: 0.3 }}
              />
            </div>
          </div>

          {/* STEP MESSAGES LIST */}
          <div className="space-y-2 font-mono text-xs mt-6">
            {SCAN_STEPS.map((stepText, idx) => {
              const isCompleted = idx < currentStepIndex;
              const isCurrent = idx === currentStepIndex;

              return (
                <div
                  key={stepText}
                  className={`flex items-center justify-between px-3 py-1.5 rounded transition-all ${
                    isCurrent
                      ? 'bg-cyan-500/10 text-cyan-300 border border-cyan-500/30 font-semibold'
                      : isCompleted
                      ? 'text-slate-400 opacity-70'
                      : 'text-slate-600 opacity-40'
                  }`}
                >
                  <span className="flex items-center gap-2">
                    <span className="text-[10px]">
                      {isCompleted ? '✓' : isCurrent ? '►' : '•'}
                    </span>
                    {stepText}
                  </span>
                  {isCurrent && (
                    <span className="text-[10px] uppercase text-cyan-400 animate-pulse">PROCESSING</span>
                  )}
                </div>
              );
            })}
          </div>

        </motion.div>
      </div>
    </AnimatePresence>
  );
}
