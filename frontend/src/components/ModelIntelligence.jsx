import React, { useEffect, useState } from 'react';
import { Layers, Database, Cpu, ShieldCheck, ArrowRight, CheckCircle2, Info } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from 'recharts';

export default function ModelIntelligence() {
  const [classesList, setClassesList] = useState([]);

  useEffect(() => {
    const apiBase = import.meta.env.VITE_API_URL || '';
    fetch(`${apiBase}/api/classes`)
      .then((res) => {
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        return res.json();
      })
      .then((data) => {
        if (data.classes) setClassesList(data.classes);
      })
      .catch((err) => console.error(err));
  }, []);

  // Group classes by manufacturer
  const groupedClasses = classesList.reduce((acc, curr) => {
    const mkr = curr.manufacturer || 'Unknown';
    if (!acc[mkr]) acc[mkr] = [];
    acc[mkr].push(curr.class_name);
    return acc;
  }, {});

  // Chart data for Manufacturer Distribution
  const manufacturerData = Object.entries(groupedClasses).map(([mkr, list]) => ({
    name: mkr,
    count: list.length,
  }));

  const ATTRIBUTION_STEPS = [
    {
      step: '01',
      title: 'Image Input',
      desc: 'Raw RGB pixel data loaded from digital evidence file.'
    },
    {
      step: '02',
      title: 'Preprocessing',
      desc: 'Resized to 224x224 input tensor & ImageNet mean/std normalized.'
    },
    {
      step: '03',
      title: 'Learned Image Features',
      desc: 'EfficientNet-B0 extracts PRNU noise, CFA artifacts, & ISP signatures.'
    },
    {
      step: '04',
      title: 'Camera Classification',
      desc: 'Linear head outputs 16-class logits converted to Softmax probabilities.'
    },
    {
      step: '05',
      title: 'Manufacturer Mapping',
      desc: 'Top model prediction mapped to known hardware manufacturer.'
    },
    {
      step: '06',
      title: 'Confidence Ranking',
      desc: 'Top-5 candidate ranking & conservative margin thresholding.'
    }
  ];

  return (
    <div className="space-y-8 animate-fade-in">
      
      {/* MODEL SPECIFICATIONS OVERVIEW */}
      <div className="bg-white border border-slate-200/80 rounded-3xl p-6 lg:p-8 shadow-forensic space-y-6">
        <div className="border-b border-slate-100 pb-4 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <span className="text-[10px] font-mono-tag font-bold tracking-wider text-slate-400 uppercase">
              DEEP LEARNING MODEL INTELLIGENCE
            </span>
            <h2 className="text-xl font-bold text-slate-900 font-heading tracking-tight flex items-center gap-2">
              <Layers className="w-5 h-5 text-blue-600" />
              Neural Architecture & Training Dataset Specs
            </h2>
            <p className="text-xs text-slate-500 mt-1">Closed-set camera attribution model trained on 16 device classes</p>
          </div>

          <span className="px-3.5 py-1.5 bg-blue-50 text-blue-700 border border-blue-200 rounded-full text-xs font-mono-tag font-bold self-start sm:self-auto shadow-sm">
            VALIDATION ACCURACY: 89.98%
          </span>
        </div>

        {/* 5 KEY MODEL STATS CARDS */}
        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-5 gap-4">
          <div className="bg-slate-50 border border-slate-200/80 rounded-2xl p-4 space-y-1">
            <span className="text-[10px] font-mono-tag text-slate-400 uppercase block">Model Architecture</span>
            <h3 className="text-sm font-bold text-slate-900 font-heading">EfficientNet-B0</h3>
            <p className="text-[11px] text-slate-500 font-mono-tag">5.3M Parameters</p>
          </div>

          <div className="bg-slate-50 border border-slate-200/80 rounded-2xl p-4 space-y-1">
            <span className="text-[10px] font-mono-tag text-slate-400 uppercase block">Supported Classes</span>
            <h3 className="text-sm font-bold text-blue-600 font-heading">16 Classes</h3>
            <p className="text-[11px] text-slate-500 font-mono-tag">Closed-Set Registry</p>
          </div>

          <div className="bg-slate-50 border border-slate-200/80 rounded-2xl p-4 space-y-1">
            <span className="text-[10px] font-mono-tag text-slate-400 uppercase block">Validation Accuracy</span>
            <h3 className="text-sm font-bold text-emerald-600 font-heading">89.98%</h3>
            <p className="text-[11px] text-slate-500 font-mono-tag">Top-1 Accuracy</p>
          </div>

          <div className="bg-slate-50 border border-slate-200/80 rounded-2xl p-4 space-y-1">
            <span className="text-[10px] font-mono-tag text-slate-400 uppercase block">Training Images</span>
            <h3 className="text-sm font-bold text-slate-900 font-heading">6,617 Images</h3>
            <p className="text-[11px] text-slate-500 font-mono-tag">Supervised Training</p>
          </div>

          <div className="bg-slate-50 border border-slate-200/80 rounded-2xl p-4 space-y-1">
            <span className="text-[10px] font-mono-tag text-slate-400 uppercase block">Validation Images</span>
            <h3 className="text-sm font-bold text-slate-900 font-heading">1,497 Images</h3>
            <p className="text-[11px] text-slate-500 font-mono-tag">Test Holdout Set</p>
          </div>
        </div>
      </div>

      {/* EDUCATIONAL SECTION: HOW CAMERA ATTRIBUTION WORKS */}
      <div className="bg-white border border-slate-200/80 rounded-3xl p-6 lg:p-8 shadow-forensic space-y-6">
        <div className="border-b border-slate-100 pb-4">
          <span className="text-[10px] font-mono-tag font-bold tracking-wider text-slate-400 uppercase">
            FORENSIC METHODOLOGY
          </span>
          <h3 className="text-lg font-bold text-slate-900 font-heading tracking-tight">
            How Camera Attribution Works
          </h3>
          <p className="text-xs text-slate-500 mt-0.5">End-to-end data processing and deep feature extraction pipeline</p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-6 gap-3">
          {ATTRIBUTION_STEPS.map((st) => (
            <div key={st.step} className="bg-slate-50 border border-slate-200/80 rounded-2xl p-4 space-y-2 relative group hover:border-blue-300 transition-all">
              <span className="text-xs font-bold font-mono-tag text-blue-600 bg-blue-100 px-2 py-0.5 rounded">
                STEP {st.step}
              </span>
              <h4 className="text-xs font-bold text-slate-900 font-heading leading-snug">{st.title}</h4>
              <p className="text-[11px] text-slate-500 leading-relaxed">{st.desc}</p>
            </div>
          ))}
        </div>
      </div>

      {/* SUPPORTED 16 CLASSES GROUPED BY MANUFACTURER */}
      <div className="bg-white border border-slate-200/80 rounded-3xl p-6 lg:p-8 shadow-forensic space-y-6">
        <div className="border-b border-slate-100 pb-4 flex items-center justify-between">
          <div>
            <span className="text-[10px] font-mono-tag font-bold tracking-wider text-slate-400 uppercase">
              CAMERA REGISTRY
            </span>
            <h3 className="text-base font-bold text-slate-900 font-heading tracking-tight flex items-center gap-2">
              <Database className="w-4 h-4 text-blue-600" />
              16 Supported Camera Classes Grouped by Manufacturer
            </h3>
          </div>
          <span className="text-xs font-mono-tag text-slate-400">9 Manufacturers</span>
        </div>

        {/* MANUFACTURER CARDS GRID */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {Object.entries(groupedClasses).map(([manufacturer, modelsList]) => (
            <div key={manufacturer} className="bg-slate-50 border border-slate-200/80 rounded-2xl p-5 space-y-3">
              <div className="flex items-center justify-between border-b border-slate-200/60 pb-2">
                <h4 className="text-sm font-bold text-slate-900 font-heading flex items-center gap-2">
                  <span className="w-2 h-2 rounded-full bg-blue-600"></span>
                  {manufacturer}
                </h4>
                <span className="text-[10px] font-mono-tag text-slate-400 font-semibold bg-white px-2 py-0.5 rounded border border-slate-200">
                  {modelsList.length} {modelsList.length === 1 ? 'Model' : 'Models'}
                </span>
              </div>

              <div className="space-y-1.5 font-mono-tag text-xs">
                {modelsList.map((m) => (
                  <div key={m} className="p-2 bg-white rounded-lg border border-slate-200/60 text-slate-800 font-semibold flex items-center justify-between">
                    <span>{m}</span>
                    <CheckCircle2 className="w-3.5 h-3.5 text-emerald-500" />
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      </div>

    </div>
  );
}
