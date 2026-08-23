/* ============================================================
   CAMERA FORENSICS - FRONTEND INTERACTION LOGIC & API ENGINE
   ============================================================ */

let currentSelectedFile = null;
let currentSampleId = "redmi14c";
let activeChart = null;
let lastAnalysisData = null;

document.addEventListener("DOMContentLoaded", () => {
    checkEngineHealth();
    loadClassesList();
    setupUploadHandlers();
    
    // Auto-load Redmi14C sample on initial load
    loadSample("redmi14c");
});

// ============================================================
// 1. ENGINE HEALTH CHECK & CLASSES LOADING
// ============================================================
async function checkEngineHealth() {
    const statusText = document.getElementById("statusText");
    try {
        const response = await fetch("/api/health");
        const data = await response.json();
        if (data.status === "online") {
            statusText.textContent = `Engine Active | PyTorch (${data.device.toUpperCase()}) | ${data.classes_count} Classes`;
        }
    } catch (e) {
        statusText.textContent = "Engine Offline";
        console.error("Health check error:", e);
    }
}

async function loadClassesList() {
    try {
        const response = await fetch("/api/classes");
        const data = await response.json();
        const grid = document.getElementById("classesGrid");
        grid.innerHTML = "";
        
        data.classes.forEach(item => {
            const chip = document.createElement("div");
            chip.className = "class-item-chip";
            chip.innerHTML = `
                <span class="chip-name">${item.class_name}</span>
                <span class="chip-maker">${item.manufacturer}</span>
            `;
            grid.appendChild(chip);
        });
    } catch (e) {
        console.error("Failed to load classes:", e);
    }
}

// ============================================================
// 2. UPLOAD & FILE INPUT HANDLERS
// ============================================================
function setupUploadHandlers() {
    const zone = document.getElementById("uploadZone");
    const input = document.getElementById("fileInput");
    const btnClear = document.getElementById("btnClear");

    zone.addEventListener("dragover", (e) => {
        e.preventDefault();
        zone.classList.add("dragover");
    });

    zone.addEventListener("dragleave", () => {
        zone.classList.remove("dragover");
    });

    zone.addEventListener("drop", (e) => {
        e.preventDefault();
        zone.classList.remove("dragover");
        if (e.dataTransfer.files && e.dataTransfer.files[0]) {
            handleFileSelection(e.dataTransfer.files[0]);
        }
    });

    input.addEventListener("change", (e) => {
        if (e.target.files && e.target.files[0]) {
            handleFileSelection(e.target.files[0]);
        }
    });

    btnClear.addEventListener("click", (e) => {
        e.stopPropagation();
        resetFileInput();
    });
}

function handleFileSelection(file) {
    currentSelectedFile = file;
    currentSampleId = null;
    
    // Clear sample button active state
    document.querySelectorAll(".sample-btn").forEach(b => b.classList.remove("active-sample"));

    const reader = new FileReader();
    reader.onload = (e) => {
        const preview = document.getElementById("imagePreview");
        preview.src = e.target.result;
        
        document.getElementById("previewFilename").textContent = file.name;
        document.getElementById("previewDims").textContent = `${(file.size / 1024).toFixed(1)} KB`;
        
        document.getElementById("uploadPrompt").classList.add("hidden");
        document.getElementById("previewContainer").classList.remove("hidden");
        document.getElementById("btnAnalyze").disabled = false;
    };
    reader.readAsDataURL(file);
}

function resetFileInput() {
    currentSelectedFile = null;
    document.getElementById("fileInput").value = "";
    document.getElementById("uploadPrompt").classList.remove("hidden");
    document.getElementById("previewContainer").classList.add("hidden");
    document.getElementById("btnAnalyze").disabled = true;
}

// ============================================================
// 3. SAMPLE SELECTOR & ANALYSIS EXECUTION
// ============================================================
function loadSample(sampleId) {
    currentSampleId = sampleId;
    currentSelectedFile = null;
    document.getElementById("fileInput").value = "";

    document.querySelectorAll(".sample-btn").forEach(b => b.classList.remove("active-sample"));
    const btn = document.getElementById("btnSampleRedmi");
    if (btn) btn.classList.add("active-sample");

    // Display preview of sample
    const preview = document.getElementById("imagePreview");
    preview.src = "/static/sample_preview.jpg"; // Placeholder or direct analysis result preview
    
    document.getElementById("uploadPrompt").classList.add("hidden");
    document.getElementById("previewContainer").classList.remove("hidden");
    document.getElementById("previewFilename").textContent = "IMG_20250724_140920.jpg (Redmi14C_5G Test)";
    document.getElementById("previewDims").textContent = "Sample Dataset File";
    document.getElementById("btnAnalyze").disabled = false;

    // Trigger analysis automatically for sample
    analyzeCurrentInput();
}

async function analyzeCurrentInput() {
    const btnText = document.getElementById("analyzeBtnText");
    const spinner = document.getElementById("analyzeSpinner");
    const btnAnalyze = document.getElementById("btnAnalyze");

    btnText.textContent = "Analyzing Evidence...";
    spinner.classList.remove("hidden");
    btnAnalyze.disabled = true;

    try {
        let response;
        if (currentSampleId) {
            response = await fetch(`/api/predict-sample/${currentSampleId}`);
        } else if (currentSelectedFile) {
            const formData = new FormData();
            formData.append("file", currentSelectedFile);
            response = await fetch("/api/predict", {
                method: "POST",
                body: formData
            });
        }

        if (!response.ok) {
            throw new Error(`API Error: ${response.statusText}`);
        }

        const data = await response.json();
        renderAnalysisResults(data);

    } catch (e) {
        alert(`Analysis Error: ${e.message}`);
        console.error(e);
    } finally {
        btnText.textContent = "Run Forensic Analysis";
        spinner.classList.add("hidden");
        btnAnalyze.disabled = false;
    }
}

// ============================================================
// 4. RENDER ANALYSIS RESULTS & CHARTS
// ============================================================
function renderAnalysisResults(data) {
    lastAnalysisData = data;

    document.getElementById("emptyState").classList.add("hidden");
    document.getElementById("resultsContent").classList.remove("hidden");

    const primary = data.primary_prediction;
    document.getElementById("manufacturerBadge").textContent = primary.manufacturer;
    document.getElementById("predictedModel").textContent = primary.camera_model;
    document.getElementById("confidenceValue").textContent = `${primary.confidence_percent.toFixed(4)}%`;
    document.getElementById("confidenceFill").style.width = `${Math.min(primary.confidence_percent, 100)}%`;
    
    const badge = document.getElementById("confidenceBadge");
    badge.textContent = primary.confidence_level;

    document.getElementById("inferenceTime").textContent = `Inference: ${data.inference_time_ms}ms`;

    // Render Visual Previews
    if (data.previews) {
        document.getElementById("highPassPreview").src = data.previews.high_pass || "";
        document.getElementById("noiseResidualPreview").src = data.previews.noise_residual || "";
    }

    // Render EXIF Table
    renderExifTable(data);

    // Render Top 5 Chart
    renderProbabilityChart(data.top_5);
}

function renderProbabilityChart(top5) {
    const ctx = document.getElementById("probabilityChart").getContext("2d");
    
    const labels = top5.map(item => item.class_name);
    const dataValues = top5.map(item => item.confidence);

    if (activeChart) {
        activeChart.destroy();
    }

    activeChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Confidence Probability (%)',
                data: dataValues,
                backgroundColor: [
                    'rgba(0, 242, 254, 0.85)',
                    'rgba(79, 172, 254, 0.5)',
                    'rgba(121, 40, 202, 0.5)',
                    'rgba(121, 40, 202, 0.35)',
                    'rgba(255, 255, 255, 0.2)'
                ],
                borderColor: [
                    '#00f2fe',
                    '#4facfe',
                    '#7928ca',
                    '#7928ca',
                    'rgba(255, 255, 255, 0.4)'
                ],
                borderWidth: 1,
                borderRadius: 6
            }]
        },
        options: {
            indexAxis: 'y',
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: (context) => ` ${context.raw.toFixed(4)}%`
                    }
                }
            },
            scales: {
                x: {
                    grid: { color: 'rgba(255, 255, 255, 0.05)' },
                    ticks: { color: '#94a3b8', font: { family: 'JetBrains Mono' } },
                    max: 100
                },
                y: {
                    grid: { display: false },
                    ticks: { color: '#f1f5f9', font: { weight: '600' } }
                }
            }
        }
    });
}

function renderExifTable(data) {
    const tbody = document.getElementById("exifTableBody");
    const notice = document.getElementById("exifNoticeText");
    tbody.innerHTML = "";

    if (data.has_exif) {
        notice.textContent = "EXIF metadata tags detected in image file.";
        Object.entries(data.exif_metadata).slice(0, 8).forEach(([tag, value]) => {
            const row = document.createElement("tr");
            row.innerHTML = `
                <td><code>${tag}</code></td>
                <td>${value}</td>
                <td><span style="color: var(--accent-green)">Independent ML Match</span></td>
            `;
            tbody.appendChild(row);
        });
    } else {
        notice.textContent = "No EXIF camera metadata present in image file (Metadata stripped / absent). ML Model identified camera independently from pixel patterns.";
        const row = document.createElement("tr");
        row.innerHTML = `
            <td><code>EXIF_CameraModel</code></td>
            <td><em>[ABSENT / STRIPPED]</em></td>
            <td><strong style="color: var(--accent-cyan)">${data.primary_prediction.camera_model} (${data.primary_prediction.confidence_percent.toFixed(4)}%)</strong></td>
        `;
        tbody.appendChild(row);
    }
}

// ============================================================
// 5. TABS & EXPORT HANDLERS
// ============================================================
function switchTab(tabName) {
    document.querySelectorAll(".tab-btn").forEach(btn => btn.classList.remove("active"));
    document.querySelectorAll(".tab-pane").forEach(pane => pane.classList.add("hidden"));

    const activeBtn = Array.from(document.querySelectorAll(".tab-btn")).find(b => b.textContent.toLowerCase().includes(tabName));
    if (activeBtn) activeBtn.classList.add("active");

    if (tabName === 'noise') document.getElementById("tabNoise").classList.remove("hidden");
    if (tabName === 'exif') document.getElementById("tabExif").classList.remove("hidden");
    if (tabName === 'classes') document.getElementById("tabClasses").classList.remove("hidden");
}

function exportReportJSON() {
    if (!lastAnalysisData) return;
    const jsonStr = JSON.stringify(lastAnalysisData, null, 2);
    const blob = new Blob([jsonStr], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `Forensic_Report_${lastAnalysisData.primary_prediction.camera_model}_${Date.now()}.json`;
    a.click();
    URL.revokeObjectURL(url);
}
