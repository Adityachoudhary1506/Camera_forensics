import React, { useState, useRef } from 'react';
import { motion } from 'framer-motion';
import { 
  Upload, 
  Sparkles, 
  ArrowRight, 
  ShieldCheck, 
  Fingerprint, 
  CheckCircle2, 
  AlertCircle, 
  Database, 
  Cpu, 
  FileText, 
  Image as ImageIcon 
} from 'lucide-react';
import ScanningModal from './ScanningModal';
import AnalysisResults from './AnalysisResults';
import BackgroundVideo from './BackgroundVideo';

export default function Dashboard({ healthData, recentAnalyses, onAddAnalysis, setActiveTab }) {
  const [selectedFile, setSelectedFile] = useState(null);
  const [filePreview, setFilePreview] = useState(null);
  const [isScanning, setIsScanning] = useState(false);
  const [scanStageText, setScanStageText] = useState('Connecting to forensic engine...');
  const [currentResult, setCurrentResult] = useState(null);
  const [errorMsg, setErrorMsg] = useState(null);

  const fileInputRef = useRef(null);
  const API_URL = import.meta.env.VITE_API_URL || 'https://camera-forensics-3.onrender.com';

  const handleFileDrop = (e) => {
    e.preventDefault();
    setErrorMsg(null);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      processFile(e.dataTransfer.files[0]);
    }
  };

  const handleFileSelect = (e) => {
    setErrorMsg(null);
    if (e.target.files && e.target.files[0]) {
      processFile(e.target.files[0]);
    }
  };

  const processFile = (file) => {
    const validExtensions = ['.jpg', '.jpeg', '.png', '.tiff', '.tif', '.webp'];
    const fileExt = file.name.substring(file.name.lastIndexOf('.')).toLowerCase();

    if (!validExtensions.includes(fileExt)) {
      setErrorMsg(`Unsupported file type '${fileExt}'. Allowed formats: JPG, JPEG, PNG, TIFF, WEBP.`);
      return;
    }

    setSelectedFile(file);
    const reader = new FileReader();
    reader.onload = (ev) => {
      setFilePreview(ev.target.result);
    };
    reader.readAsDataURL(file);
  };

  // Benchmark Quick Sample Handler
  const handleQuickSample = async () => {
    setErrorMsg(null);
    setIsScanning(true);
    setScanStageText('Connecting to Render forensic engine...');
    setCurrentResult(null);

    try {
      await new Promise((res) => setTimeout(res, 2200));

      const endpoint = `${API_URL}/api/predict-sample/redmi14c`;
      console.log("API URL:", API_URL);
      console.log("Sample analysis endpoint:", endpoint);

      let res;
      try {
        res = await fetch(endpoint);
      } catch (err) {
        console.warn("First sample fetch failed, retrying for Render cold start...", err);
        setScanStageText('Render backend waking up (cold start)...');
        await new Promise((r) => setTimeout(r, 3000));
        res = await fetch(endpoint);
      }

      console.log("Response status:", res.status);
      console.log("Response content type:", res.headers.get("content-type"));

      const rawText = await res.text();
      let data = null;

      try {
        data = JSON.parse(rawText);
      } catch {
        const errorSnippet = rawText.length > 200 ? `${rawText.slice(0, 200)}...` : rawText;
        throw new Error(`Render backend returned non-JSON response (HTTP ${res.status}): ${errorSnippet}`);
      }

      if (!res.ok) {
        throw new Error(data.detail || data.message || `HTTP ${res.status}`);
      }

      setCurrentResult(data);
      if (data.sample_image_url) {
        const fullSampleUrl = data.sample_image_url.startsWith('http')
          ? data.sample_image_url
          : `${API_URL}${data.sample_image_url}`;
        setFilePreview(fullSampleUrl);
      }
      onAddAnalysis(data);
    } catch (e) {
      setErrorMsg(`Sample Analysis Error: ${e.message}`);
    } finally {
      setIsScanning(false);
    }
  };

  // Main Image Analysis Handler (POST /api/analyze with FormData)
  const handleInitiateAnalysis = async () => {
    if (!selectedFile) return;

    setErrorMsg(null);
    setIsScanning(true);
    setScanStageText('Uploading evidence to forensic engine...');
    setCurrentResult(null);

    try {
      const endpoint = `${API_URL}/api/analyze`;

      console.log("=== FORENSIC UPLOAD DEBUG LOG ===");
      console.log("API URL:", API_URL);
      console.log("Selected file:", selectedFile?.name);
      console.log("Analysis endpoint:", endpoint);

      const formData = new FormData();
      formData.append('image', selectedFile);

      // Animation delay promise for scanning modal
      const scanPromise = new Promise((res) => setTimeout(res, 2400));

      // Network fetch with Render cold start retry fallback
      const apiCall = async () => {
        try {
          return await fetch(endpoint, {
            method: 'POST',
            body: formData
          });
        } catch (networkErr) {
          console.warn("First upload request failed, retrying once for Render spin-up...", networkErr);
          setScanStageText('Render server spinning up (cold start retry)...');
          await new Promise((r) => setTimeout(r, 3000));
          return await fetch(endpoint, {
            method: 'POST',
            body: formData
          });
        }
      };

      const [_, response] = await Promise.all([scanPromise, apiCall()]);

      console.log("Response status:", response.status);
      console.log("Response content type:", response.headers.get("content-type"));

      if (!response.ok) {
        const text = await response.text();
        throw new Error(`Render backend returned HTTP ${response.status}: ${text.slice(0, 300)}`);
      }

      const contentType = response.headers.get("content-type") || "";
      if (!contentType.includes("application/json")) {
        const text = await response.text();
        throw new Error(`Render backend returned non-JSON response: ${text.slice(0, 300)}`);
      }

      const data = await response.json();
      setCurrentResult(data);
      onAddAnalysis(data);

    } catch (e) {
      console.error("Forensic analysis failure:", e);
      setErrorMsg(`Analysis Error: ${e.message}`);
    } finally {
      setIsScanning(false);
    }
  };

  const handleReset = () => {
    setSelectedFile(null);
    setFilePreview(null);
    setCurrentResult(null);
    setErrorMsg(null);
  };

  if (currentResult) {
    return (
      <AnalysisResults
        analysisData={currentResult}
        originalImageSrc={filePreview || '/dataset/test/Redmi14C_5G/IMG_20250724_140920.jpg'}
        onReset={handleReset}
      />
    );
  }

  return (
    <div className="space-y-8 animate-fade-in">
      
      {/* SCANNING OVERLAY MODAL */}
      <ScanningModal isOpen={isScanning} customText={scanStageText} />

      {/* HERO HEADLINE SECTION */}
      <div className="flex flex-col lg:flex-row lg:items-end justify-between gap-6">
        <div className="space-y-3 max-w-3xl">
          <span className="text-[11px] font-mono-tag font-bold tracking-widest text-slate-400 uppercase">
            ASHWATHAMA FORENSIC AI / OVERVIEW
          </span>
          <h1 className="text-4xl sm:text-5xl lg:text-5xl font-extrabold text-slate-900 tracking-tight font-heading leading-[1.1]">
            Identify the camera <br />
            <span className="text-blue-600">behind the image.</span>
          </h1>
          <p className="text-sm text-slate-600 leading-relaxed font-normal pt-1">
            AI-powered forensic analysis of sensor fingerprints, imaging artifacts, and processing traces — without relying on metadata.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-3">
          <span className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-blue-50 border border-blue-200/80 text-blue-700 text-xs font-mono-tag font-semibold">
            <Sparkles className="w-3.5 h-3.5 text-blue-600" />
            Metadata-independent forensic analysis
          </span>
          <button 
            onClick={() => setActiveTab && setActiveTab('methodology')}
            className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-white border border-slate-200 hover:border-slate-300 text-slate-700 text-xs font-semibold shadow-sm transition-all hover:bg-slate-50"
          >
            View methodology <ArrowRight className="w-3.5 h-3.5" />
          </button>
        </div>
      </div>

      {/* BLUEPRINT NAVY HERO BANNER CARD WITH AUTOPLAY BACKGROUND VIDEO */}
      <div className="relative overflow-hidden rounded-3xl bg-[#0b1e36] text-white p-8 lg:p-10 shadow-2xl border border-blue-900/40 min-h-[300px] flex items-center">
        
        {/* AUTOPLAY MUTED BACKGROUND VIDEO COMPONENT */}
        <BackgroundVideo overlayOpacity="bg-gradient-to-r from-[#061224]/95 via-[#0b1e36]/90 to-[#091e3a]/80" />

        <div className="relative z-20 w-full grid grid-cols-1 lg:grid-cols-3 gap-8 items-center">
          
          <div className="lg:col-span-2 space-y-4">
            <span className="inline-block text-[10px] font-mono-tag font-bold tracking-widest text-cyan-300 uppercase px-3 py-1 bg-blue-950/90 rounded-md border border-cyan-500/40 shadow-sm">
              ASHWATHAMA FORENSIC ENGINE v1.0
            </span>

            <h2 className="text-3xl sm:text-4xl font-extrabold tracking-tight font-heading text-white">
              From pixels to provenance.
            </h2>

            <p className="text-sm text-slate-300 max-w-xl leading-relaxed font-normal">
              Every image carries a latent sensor signature. Surface it, measure it, understand its likely source.
            </p>

            {/* STATS METRIC ROW */}
            <div className="flex flex-wrap items-center gap-8 sm:gap-10 pt-4 font-mono-tag">
              <div>
                <div className="text-2xl font-black text-cyan-300">89.98%</div>
                <div className="text-[11px] text-slate-300 font-semibold uppercase tracking-wider">validation accuracy</div>
              </div>
              <div className="hidden sm:block h-8 w-px bg-slate-700"></div>
              <div>
                <div className="text-2xl font-black text-white">{healthData?.classes || 16}</div>
                <div className="text-[11px] text-slate-300 font-semibold uppercase tracking-wider">camera families</div>
              </div>
              <div className="hidden sm:block h-8 w-px bg-slate-700"></div>
              <div>
                <div className="text-2xl font-black text-blue-400">6</div>
                <div className="text-[11px] text-slate-300 font-semibold uppercase tracking-wider">evidence signals</div>
              </div>
            </div>
          </div>

          {/* RIGHT SIDE FINGERPRINT RADAR GRAPHIC */}
          <div className="flex justify-center lg:justify-end">
            <div className="relative w-36 h-36 flex items-center justify-center">
              <div className="absolute inset-0 border border-cyan-400/40 rounded-full animate-pulse"></div>
              <div className="absolute inset-2 border border-dashed border-cyan-300/30 rounded-full"></div>
              
              <div className="w-20 h-20 rounded-full bg-blue-900/70 backdrop-blur-md border border-cyan-400/50 flex items-center justify-center shadow-lg">
                <Fingerprint className="w-10 h-10 text-cyan-300" />
              </div>

              <span className="absolute -bottom-2 text-[9px] font-mono-tag font-bold text-cyan-300 bg-[#061224] px-2.5 py-0.5 rounded-full border border-cyan-500/40 shadow-md">
                PRNU / FFT / CFA
              </span>
            </div>
          </div>

        </div>
      </div>

      {/* WORKSPACE & SYSTEM OVERVIEW GRID */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        
        {/* LEFT 2-COL: ANALYSIS WORKSPACE (UPLOAD DROPZONE) */}
        <div className="lg:col-span-2 bg-white border border-slate-200/80 rounded-2xl p-6 lg:p-8 shadow-forensic space-y-6">
          <div className="flex items-center justify-between border-b border-slate-100 pb-4">
            <div>
              <span className="text-[10px] font-mono-tag font-bold tracking-wider text-slate-400 uppercase">
                ANALYSIS WORKSPACE
              </span>
              <h3 className="text-lg font-bold text-slate-900 font-heading">
                Forensic Image Analysis
              </h3>
              <p className="text-xs text-slate-500 mt-0.5">Identify likely source cameras through image-level forensic traces.</p>
            </div>

            <div className="flex items-center gap-1.5 px-3 py-1 bg-slate-100 rounded-full border border-slate-200 text-slate-600 text-xs font-mono-tag font-medium">
              <span className="w-1.5 h-1.5 rounded-full bg-slate-400"></span>
              <span>Metadata usage: disabled</span>
            </div>
          </div>

          {/* ERROR ALERT */}
          {errorMsg && (
            <div className="p-3.5 bg-rose-50 border border-rose-200 rounded-xl flex items-center gap-3 text-xs text-rose-700 font-mono-tag">
              <AlertCircle className="w-4 h-4 text-rose-500 shrink-0" />
              <span>{errorMsg}</span>
            </div>
          )}

          {/* DROP EVIDENCE BOX */}
          <div
            onDragOver={(e) => e.preventDefault()}
            onDrop={handleFileDrop}
            onClick={() => fileInputRef.current?.click()}
            className="border-2 border-dashed border-slate-200 hover:border-blue-500 rounded-2xl p-8 bg-slate-50/50 hover:bg-blue-50/30 transition-all cursor-pointer text-center relative overflow-hidden group min-h-[220px] flex flex-col items-center justify-center"
          >
            <input
              type="file"
              ref={fileInputRef}
              onChange={handleFileSelect}
              accept=".jpg,.jpeg,.png,.tiff,.tif,.webp"
              className="hidden"
            />

            {filePreview ? (
              <div className="space-y-3">
                <div className="w-32 h-32 mx-auto rounded-xl overflow-hidden border border-slate-200 shadow-md relative group">
                  <img src={filePreview} alt="Evidence Preview" className="w-full h-full object-cover" />
                </div>
                <div className="text-xs font-mono-tag font-bold text-slate-800">{selectedFile?.name}</div>
                <span className="text-[11px] text-slate-400">Click to choose a different evidence image</span>
              </div>
            ) : (
              <div className="space-y-3">
                <div className="w-14 h-14 mx-auto rounded-2xl bg-white border border-slate-200 shadow-sm flex items-center justify-center text-blue-600 group-hover:scale-110 transition-transform">
                  <Upload className="w-6 h-6 stroke-[2.2]" />
                </div>
                <div>
                  <h4 className="text-sm font-bold text-slate-800 font-heading">DROP DIGITAL EVIDENCE HERE</h4>
                  <p className="text-xs text-slate-400 mt-1">or click to browse local filesystem</p>
                </div>
                <span className="inline-block text-[10px] font-mono-tag text-slate-400 bg-slate-100 px-2.5 py-1 rounded">
                  Supported formats: JPG, JPEG, PNG, TIFF, WEBP
                </span>
              </div>
            )}
          </div>

          {/* INITIATE ANALYSIS BUTTON */}
          <button
            onClick={handleInitiateAnalysis}
            disabled={!selectedFile}
            className="w-full py-4 rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-bold font-heading tracking-wide text-sm shadow-lg shadow-blue-600/25 disabled:opacity-40 disabled:cursor-not-allowed transition-all flex items-center justify-center gap-2"
          >
            <Sparkles className="w-4 h-4" />
            Initiate Forensic Analysis
          </button>
        </div>

        {/* RIGHT 1-COL: SYSTEM OVERVIEW & BENCHMARK DESK */}
        <div className="bg-white border border-slate-200/80 rounded-2xl p-6 shadow-forensic space-y-6">
          <div className="border-b border-slate-100 pb-4">
            <span className="text-[10px] font-mono-tag font-bold tracking-wider text-slate-400 uppercase">
              SYSTEM OVERVIEW
            </span>
            <h3 className="text-lg font-bold text-slate-900 font-heading">
              Evidence desk
            </h3>
          </div>

          {/* BENCHMARK SAMPLE BUTTON CARD */}
          <div className="bg-slate-50 border border-slate-200/80 rounded-xl p-4 space-y-3">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-xl bg-blue-100 text-blue-700 flex items-center justify-center text-lg font-bold">
                📱
              </div>
              <div>
                <h4 className="text-xs font-bold text-slate-900 font-heading">Redmi 14C 5G</h4>
                <p className="text-[10px] font-mono-tag text-slate-400">Benchmark Dataset Sample</p>
              </div>
            </div>

            <button
              onClick={handleQuickSample}
              className="w-full py-2 rounded-lg bg-white hover:bg-slate-100 border border-slate-200 text-xs font-semibold text-blue-600 transition-colors flex items-center justify-center gap-1.5 shadow-sm"
            >
              Test Benchmark Sample <ArrowRight className="w-3.5 h-3.5" />
            </button>
          </div>

          {/* RECENT ANALYSES LIST */}
          <div className="space-y-3 pt-2">
            <span className="text-[10px] font-mono-tag font-bold tracking-wider text-slate-400 uppercase">
              Recent Forensic History
            </span>

            {recentAnalyses.length === 0 ? (
              <p className="text-xs text-slate-400 italic">No recent evidence analyzed in session.</p>
            ) : (
              <div className="space-y-2 max-h-56 overflow-y-auto pr-1">
                {recentAnalyses.map((item, idx) => (
                  <div key={idx} className="p-3 bg-slate-50 border border-slate-200/80 rounded-xl text-xs flex items-center justify-between">
                    <div>
                      <span className="font-bold text-slate-900 block font-heading">{item.camera_model || item.camera}</span>
                      <span className="text-[10px] text-slate-400 font-mono-tag">{item.manufacturer}</span>
                    </div>
                    <span className="font-mono-tag font-bold text-blue-600">{item.confidence.toFixed(2)}%</span>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

      </div>

    </div>
  );
}
