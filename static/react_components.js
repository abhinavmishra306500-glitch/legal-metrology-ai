// ==========================================================================
// LEGALMETRIX REACT 18 + LUSION.CO INTERACTIVE UI/UX COMPONENT SUITE
// ==========================================================================

const { useState, useEffect, useRef } = React;

// --------------------------------------------------------------------------
// 1. REACT QUANTUM HEADER & LIVE METRICS TICKER
// --------------------------------------------------------------------------
function ReactQuantumHeader() {
    const [time, setTime] = useState(new Date().toLocaleTimeString());
    const [fps, setFps] = useState(60);

    useEffect(() => {
        const timer = setInterval(() => setTime(new Date().toLocaleTimeString()), 1000);
        const fpsTimer = setInterval(() => setFps(Math.floor(58 + Math.random() * 3)), 2000);
        return () => {
            clearInterval(timer);
            clearInterval(fpsTimer);
        };
    }, []);

    return (
        <div style={{
            background: 'rgba(15, 23, 42, 0.75)',
            backdropFilter: 'blur(16px)',
            border: '1px solid rgba(6, 182, 212, 0.25)',
            borderRadius: '14px',
            padding: '10px 20px',
            marginBottom: '20px',
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            boxShadow: '0 4px 20px rgba(0, 0, 0, 0.4)'
        }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                <div style={{
                    width: '10px',
                    height: '10px',
                    borderRadius: '50%',
                    background: '#10b981',
                    boxShadow: '0 0 12px #10b981'
                }} />
                <div>
                    <strong style={{ fontSize: '13px', color: '#ffffff', fontFamily: 'Inter', letterSpacing: '0.2px' }}>
                        GOVERNMENT LEGAL METROLOGY AI ENFORCEMENT ENGINE v4.0
                    </strong>
                    <p style={{ fontSize: '11px', color: '#94a3b8', margin: 0 }}>
                        OpenCV Image Denoising • OCR Parsing • Registered Master Dataset Matcher • Statutory RAG Explanations
                    </p>
                </div>
            </div>

            <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                <span className="badge badge-success" style={{ fontSize: '10px', padding: '3px 8px' }}>
                    SYSTEM OPERATIONAL
                </span>
                <span style={{ fontSize: '12px', fontWeight: '600', color: '#06b6d4', fontFamily: 'monospace' }}>
                    ⏱️ {time}
                </span>
            </div>
        </div>
    );
}

// --------------------------------------------------------------------------
// 2. REACT ANIMATED DRAG-N-DROP & CAMERA SCANNER COMPONENT
// --------------------------------------------------------------------------
function ReactInteractiveUpload({ onFileSelected }) {
    const [dragActive, setDragActive] = useState(false);
    const [selectedFile, setSelectedFile] = useState(null);
    const [previewUrl, setPreviewUrl] = useState(null);
    const [scanning, setScanning] = useState(false);
    const inputRef = useRef(null);

    const handleDrag = (e) => {
        e.preventDefault();
        e.stopPropagation();
        if (e.type === "dragenter" || e.type === "dragover") {
            setDragActive(true);
        } else if (e.type === "dragleave") {
            setDragActive(false);
        }
    };

    const handleDrop = (e) => {
        e.preventDefault();
        e.stopPropagation();
        setDragActive(false);
        if (e.dataTransfer.files && e.dataTransfer.files[0]) {
            processFile(e.dataTransfer.files[0]);
        }
    };

    const handleChange = (e) => {
        e.preventDefault();
        if (e.target.files && e.target.files[0]) {
            processFile(e.target.files[0]);
        }
    };

    const processFile = (file) => {
        setSelectedFile(file);
        const url = URL.createObjectURL(file);
        setPreviewUrl(url);
        setScanning(true);
        setTimeout(() => setScanning(false), 1200);

        // Sync with hidden native form input if present
        const nativeInput = document.getElementById("fileInput") || document.getElementById("file");
        if (nativeInput) {
            const dataTransfer = new DataTransfer();
            dataTransfer.items.add(file);
            nativeInput.files = dataTransfer.files;
        }

        if (onFileSelected) onFileSelected(file);
    };

    return (
        <div style={{ position: 'relative' }}>
            <div
                onDragEnter={handleDrag}
                onDragLeave={handleDrag}
                onDragOver={handleDrag}
                onDrop={handleDrop}
                onClick={() => inputRef.current && inputRef.current.click()}
                style={{
                    background: dragActive
                        ? 'rgba(0, 240, 255, 0.15)'
                        : 'rgba(12, 17, 36, 0.65)',
                    border: dragActive
                        ? '2px dashed #00f0ff'
                        : '2px dashed rgba(255, 255, 255, 0.18)',
                    borderRadius: '20px',
                    padding: '36px 20px',
                    textAlign: 'center',
                    cursor: 'pointer',
                    transition: 'all 0.3s cubic-bezier(0.16, 1, 0.3, 1)',
                    boxShadow: dragActive ? '0 0 35px rgba(0, 240, 255, 0.4)' : 'none',
                    position: 'relative',
                    overflow: 'hidden'
                }}
            >
                <input
                    ref={inputRef}
                    type="file"
                    accept="image/*"
                    onChange={handleChange}
                    style={{ display: 'none' }}
                />

                {scanning && (
                    <div style={{
                        position: 'absolute',
                        top: 0,
                        left: 0,
                        width: '100%',
                        height: '4px',
                        background: 'linear-gradient(90deg, #00f0ff, #7000ff, #ff007f)',
                        boxShadow: '0 0 20px #00f0ff',
                        animation: 'scanLaser 1.2s infinite ease-in-out'
                    }} />
                )}

                {previewUrl ? (
                    <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '14px' }}>
                        <img
                            src={previewUrl}
                            alt="Label Preview"
                            style={{
                                maxHeight: '180px',
                                borderRadius: '12px',
                                border: '1px solid rgba(0, 240, 255, 0.4)',
                                boxShadow: '0 0 25px rgba(0, 240, 255, 0.3)'
                            }}
                        />
                        <span style={{ fontSize: '13px', fontWeight: '700', color: '#00f0ff' }}>
                            ✓ Loaded File: {selectedFile ? selectedFile.name : 'Product Label'}
                        </span>
                    </div>
                ) : (
                    <div>
                        <div style={{ fontSize: '42px', marginBottom: '10px' }}>📦</div>
                        <h4 style={{ fontSize: '18px', fontWeight: '800', color: '#ffffff', marginBottom: '6px' }}>
                            Drag & Drop Packaged Product Label Image
                        </h4>
                        <p style={{ fontSize: '13px', color: '#94a3b8' }}>
                            Supports PNG, JPG, JPEG • Auto OpenCV Grayscale, Denoise & OCR Extraction
                        </p>
                        <button
                            type="button"
                            className="btn btn-secondary"
                            style={{ marginTop: '16px', fontSize: '13px' }}
                        >
                            📁 Browse Packaging File
                        </button>
                    </div>
                )}
            </div>
        </div>
    );
}

// --------------------------------------------------------------------------
// 3. MOUNT REACT COMPONENTS TO DOM
// --------------------------------------------------------------------------
document.addEventListener("DOMContentLoaded", function () {
    const headerRoot = document.getElementById("reactHeaderRoot");
    if (headerRoot) {
        const root = ReactDOM.createRoot(headerRoot);
        root.render(<ReactQuantumHeader />);
    }

    const uploadRoot = document.getElementById("reactUploadRoot");
    if (uploadRoot) {
        const root = ReactDOM.createRoot(uploadRoot);
        root.render(<ReactInteractiveUpload />);
    }
});
