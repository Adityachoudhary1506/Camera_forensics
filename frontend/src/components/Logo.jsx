import React from 'react';

export default function Logo({ className = "w-8 h-8", showText = true, textLayout = "horizontal" }) {
  return (
    <div className={`flex items-center ${textLayout === 'vertical' ? 'flex-col text-center' : 'gap-3'}`}>
      
      {/* ASHWATHAMA FORENSIC EMBLEM */}
      <div className={`relative shrink-0 ${className} flex items-center justify-center`}>
        <svg viewBox="0 0 100 100" fill="none" xmlns="http://www.w3.org/2000/svg" className="w-full h-full">
          <defs>
            <linearGradient id="ashwathama-grad-1" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stopColor="#2563eb" />
              <stop offset="100%" stopColor="#0284c7" />
            </linearGradient>
            <linearGradient id="ashwathama-grad-2" x1="0%" y1="100%" x2="100%" y2="0%">
              <stop offset="0%" stopColor="#06b6d4" />
              <stop offset="100%" stopColor="#3b82f6" />
            </linearGradient>
            <radialGradient id="ashwathama-glow" cx="50%" cy="50%" r="50%">
              <stop offset="0%" stopColor="#38bdf8" stopOpacity="0.4" />
              <stop offset="100%" stopColor="#0284c7" stopOpacity="0" />
            </radialGradient>
          </defs>

          {/* Outer Ambient Glow */}
          <circle cx="50" cy="50" r="46" fill="url(#ashwathama-glow)" />

          {/* Hexagonal Guardian Shield Frame */}
          <polygon points="50,6 88,27 88,73 50,94 12,73 12,27" fill="#0b1e36" stroke="url(#ashwathama-grad-1)" strokeWidth="3.5" strokeLinejoin="round" />

          {/* Inner Camera Lens Aperture Ring */}
          <circle cx="50" cy="50" r="28" fill="#061224" stroke="url(#ashwathama-grad-2)" strokeWidth="2.5" />
          
          {/* Aperture Blades */}
          <path d="M 50 22 L 68 40" stroke="#38bdf8" strokeWidth="1.5" opacity="0.7" />
          <path d="M 78 50 L 60 68" stroke="#38bdf8" strokeWidth="1.5" opacity="0.7" />
          <path d="M 50 78 L 32 60" stroke="#38bdf8" strokeWidth="1.5" opacity="0.7" />
          <path d="M 22 50 L 40 32" stroke="#38bdf8" strokeWidth="1.5" opacity="0.7" />

          {/* Stylized Gem / Guardian Forensic Sensor Core */}
          <path d="M 50 34 L 62 50 L 50 66 L 38 50 Z" fill="url(#ashwathama-grad-1)" stroke="#67e8f9" strokeWidth="1.5" />
          
          {/* Sensor Center Pulse */}
          <circle cx="50" cy="50" r="4" fill="#ffffff" />

          {/* Tech Reticle Target Marks */}
          <line x1="50" y1="10" x2="50" y2="18" stroke="#38bdf8" strokeWidth="2" />
          <line x1="50" y1="82" x2="50" y2="90" stroke="#38bdf8" strokeWidth="2" />
          <line x1="10" y1="50" x2="18" y2="50" stroke="#38bdf8" strokeWidth="2" />
          <line x1="82" y1="50" x2="90" y2="50" stroke="#38bdf8" strokeWidth="2" />
        </svg>
      </div>

      {/* TEXT BRANDING */}
      {showText && (
        <div className="flex flex-col text-left">
          <div className="flex items-center gap-1.5 leading-none">
            <span className="text-base font-extrabold tracking-tight text-slate-900 font-heading">
              Ashwathama
            </span>
            <span className="text-base font-black tracking-tight text-blue-600 font-heading">
              Forensic AI
            </span>
          </div>
          <span className="text-[10px] font-mono-tag font-bold tracking-widest text-slate-400 uppercase mt-1">
            Digital Image & Camera Forensics
          </span>
        </div>
      )}

    </div>
  );
}
