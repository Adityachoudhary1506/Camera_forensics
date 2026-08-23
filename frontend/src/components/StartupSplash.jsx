import React, { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { ArrowRight, Activity, Shield, Sparkles } from 'lucide-react';
import Logo from './Logo';
import introVideo from '../assets/add this on startup.mp4';

export default function StartupSplash({ onComplete }) {
  const [isFadingOut, setIsFadingOut] = useState(false);
  const [statusMessage, setStatusMessage] = useState('INITIALIZING FORENSIC ENGINE...');
  const [systemOnline, setSystemOnline] = useState(false);
  const videoRef = useRef(null);

  useEffect(() => {
    // Sequential status messages for cinematic initialization
    const timer1 = setTimeout(() => {
      setStatusMessage('LOADING EFFICIENTNET-B0 WEIGHTS...');
    }, 1500);

    const timer2 = setTimeout(() => {
      setStatusMessage('CALIBRATING SENSOR NOISE SIGNATURES...');
      setSystemOnline(true);
    }, 3200);

    // Fallback safety timer: ensure splash closes even if video fails/blocks
    const fallbackTimer = setTimeout(() => {
      handleFinish();
    }, 10000);

    return () => {
      clearTimeout(timer1);
      clearTimeout(timer2);
      clearTimeout(fallbackTimer);
    };
  }, []);

  const handleFinish = () => {
    if (isFadingOut) return;
    setIsFadingOut(true);
    
    // Pause video to free hardware decoders
    if (videoRef.current) {
      videoRef.current.pause();
    }

    // Smooth 700ms transition to main interface
    setTimeout(() => {
      if (onComplete) onComplete();
    }, 750);
  };

  const handleVideoEnded = () => {
    handleFinish();
  };

  const handleVideoError = () => {
    console.warn('Startup video load error. Falling back to dashboard.');
    handleFinish();
  };

  return (
    <AnimatePresence>
      {!isFadingOut && (
        <motion.div
          initial={{ opacity: 1 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0, scale: 1.02 }}
          transition={{ duration: 0.75, ease: [0.16, 1, 0.3, 1] }}
          className="fixed inset-0 z-[9999] bg-[#061224] text-white overflow-hidden flex items-center justify-center font-sans select-none"
        >
          {/* BACKGROUND VIDEO PLAYER */}
          <div className="absolute inset-0 w-full h-full overflow-hidden">
            <video
              ref={videoRef}
              autoPlay
              muted
              playsInline
              controls={false}
              onEnded={handleVideoEnded}
              onError={handleVideoError}
              className="w-full h-full object-cover scale-105"
            >
              <source src={introVideo} type="video/mp4" />
            </video>

            {/* FORENSIC TECH OVERLAY GRADIENT */}
            <div className="absolute inset-0 bg-gradient-to-t from-[#061224] via-[#0b1e36]/85 to-[#061224]/90 z-10" />

            {/* BLUEPRINT GRID RETICLE OVERLAY */}
            <div className="absolute inset-0 bg-grid-blueprint opacity-30 z-10 pointer-events-none" />
          </div>

          {/* CENTER BRANDING & LOADING CARD */}
          <div className="relative z-20 flex flex-col items-center text-center px-6 max-w-xl space-y-6 animate-fade-in">
            
            {/* LOGO EMBLEM */}
            <div className="p-4 bg-blue-950/60 rounded-3xl border border-cyan-400/30 backdrop-blur-md shadow-2xl shadow-cyan-500/10">
              <Logo className="w-16 h-16 sm:w-20 sm:h-20" showText={false} />
            </div>

            {/* TITLE BRANDING */}
            <div className="space-y-1">
              <h1 className="text-3xl sm:text-5xl font-black tracking-tight font-heading text-white">
                Ashwathama <span className="text-blue-500">Forensic AI</span>
              </h1>
              <p className="text-xs sm:text-sm font-mono-tag text-cyan-300 font-bold tracking-widest uppercase pt-1">
                Digital Image & Camera Forensics
              </p>
            </div>

            {/* INITIALIZATION LOADING STATUS */}
            <div className="bg-slate-900/80 border border-slate-700/60 backdrop-blur-md rounded-2xl p-5 w-full max-w-md space-y-3 shadow-inner">
              <div className="flex items-center justify-between text-xs font-mono-tag">
                <span className="flex items-center gap-2 text-cyan-400 font-bold">
                  <span className="relative flex h-2 w-2">
                    <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-cyan-400 opacity-75"></span>
                    <span className="relative inline-flex rounded-full h-2 w-2 bg-cyan-500"></span>
                  </span>
                  {statusMessage}
                </span>
                <span className="text-slate-400 font-bold">v1.0</span>
              </div>

              {/* PROGRESS BAR */}
              <div className="w-full bg-slate-800 h-1.5 rounded-full overflow-hidden relative">
                <motion.div
                  className="h-full bg-gradient-to-r from-blue-600 via-cyan-400 to-blue-500 rounded-full"
                  initial={{ width: "5%" }}
                  animate={{ width: "100%" }}
                  transition={{ duration: 4.5, ease: "easeInOut" }}
                />
              </div>

              <div className="flex items-center justify-between text-[10px] font-mono-tag text-slate-400">
                <span>AI FORENSIC ENGINE V1.0</span>
                <span className={systemOnline ? 'text-emerald-400 font-bold' : 'text-slate-500'}>
                  {systemOnline ? '● SYSTEM ONLINE' : 'INITIALIZING...'}
                </span>
              </div>
            </div>

          </div>

          {/* SKIP INTRO BUTTON */}
          <button
            onClick={handleFinish}
            className="fixed bottom-6 right-6 z-[10000] flex items-center gap-2 px-4 py-2.5 bg-slate-900/80 hover:bg-slate-800 text-cyan-300 hover:text-white border border-cyan-500/40 rounded-full text-xs font-mono-tag font-bold transition-all shadow-xl backdrop-blur-md hover:scale-105 active:scale-95"
          >
            <span>SKIP INTRO</span>
            <ArrowRight className="w-4 h-4" />
          </button>

        </motion.div>
      )}
    </AnimatePresence>
  );
}
