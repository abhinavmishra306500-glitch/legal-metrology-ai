/* =========================================================
   LEGALMETRIX THREE.JS 3D PACKAGE SCANNER & ANIMATION ENGINE
   ========================================================= */

(function () {
    let scene, camera, renderer;
    let packageGroup, packageMesh, scanBeam, scanLight, particleSystem;
    let clock = new THREE.Clock();
    let isScanning = false;
    let isWebGLEnabled = true;
    let scanAnimationPhase = 0; // 0: Idle, 1: Init, 2: Image, 3: OCR, 4: Rules, 5: Result
    let beamDirection = -1;

    // Initialize 3D Package Scanner when DOM loads
    document.addEventListener('DOMContentLoaded', () => {
        initThreeJsScanner();
        setupFormIntervention();
        checkPageRenderedResult();
    });

    function initThreeJsScanner() {
        const container = document.getElementById('threeScannerContainer');
        const canvas = document.getElementById('threeScannerCanvas');
        const fallback = document.getElementById('scannerCssFallback');

        if (!container || !canvas) return;

        // 1. WebGL Renderer Initialization
        try {
            renderer = new THREE.WebGLRenderer({
                canvas: canvas,
                alpha: true,
                antialias: true,
                powerPreference: 'high-performance'
            });
        } catch (e) {
            console.warn('WebGL unavailable for 3D Scanner. Enabling CSS fallback visualizer.', e);
            if (canvas) canvas.style.display = 'none';
            if (fallback) fallback.style.display = 'flex';
            isWebGLEnabled = false;
            return;
        }

        const width = container.clientWidth || 600;
        const height = container.clientHeight || 380;

        renderer.setSize(width, height);
        renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));

        // 2. Scene & Camera Setup
        scene = new THREE.Scene();
        camera = new THREE.PerspectiveCamera(45, width / height, 0.1, 100);
        camera.position.set(0, 0.2, 4.8);

        // 3. Lighting Setup
        const ambientLight = new THREE.AmbientLight(0xffffff, 0.7);
        scene.add(ambientLight);

        const dirLight = new THREE.DirectionalLight(0x06b6d4, 1.4);
        dirLight.position.set(3, 5, 4);
        scene.add(dirLight);

        scanLight = new THREE.PointLight(0xa5f3fc, 2.0, 6);
        scanLight.position.set(0, 0, 1.5);
        scene.add(scanLight);

        // 4. Construct 3D Package & Scanning Beam Mesh
        createPackageAndBeamMesh();

        // 5. Start Animation Loop
        animateScanner();

        // Window Resize Handling
        window.addEventListener('resize', () => {
            if (!container || !renderer || !camera) return;
            const w = container.clientWidth || 600;
            const h = container.clientHeight || 380;
            camera.aspect = w / h;
            camera.updateProjectionMatrix();
            renderer.setSize(w, h);
        });
    }

    function createPackageAndBeamMesh() {
        packageGroup = new THREE.Group();

        // A. 3D Packaged Consumer Commodity Box
        const packageGeo = new THREE.BoxGeometry(1.6, 2.2, 0.6);
        
        // Materials matching LegalMetrix Dark Metallic Theme
        const boxMaterial = new THREE.MeshStandardMaterial({
            color: 0x0f172a, // Dark Navy Metallic
            metalness: 0.8,
            roughness: 0.2
        });

        const labelMaterial = new THREE.MeshStandardMaterial({
            color: 0x1e293b, // Label Faceplate
            metalness: 0.5,
            roughness: 0.3
        });

        // Face materials (front face has custom label texture styling)
        const materials = [
            boxMaterial, boxMaterial, boxMaterial, boxMaterial,
            labelMaterial, // Front face
            boxMaterial
        ];

        packageMesh = new THREE.Mesh(packageGeo, materials);
        packageGroup.add(packageMesh);

        // B. Cyan Edge Border Trim Lines
        const edgesGeo = new THREE.EdgesGeometry(packageGeo);
        const edgesMat = new THREE.LineBasicMaterial({ color: 0x06b6d4, linewidth: 2 });
        const wireframe = new THREE.LineSegments(edgesGeo, edgesMat);
        packageGroup.add(wireframe);

        // C. Bright Cyan Scanning Beam Plane
        const beamGeo = new THREE.PlaneGeometry(2.4, 0.08);
        const beamMat = new THREE.MeshStandardMaterial({
            color: 0x06b6d4,
            emissive: 0xa5f3fc,
            emissiveIntensity: 1.5,
            side: THREE.DoubleSide,
            transparent: true,
            opacity: 0.95
        });
        scanBeam = new THREE.Mesh(beamGeo, beamMat);
        scanBeam.position.set(0, 1.2, 0.35);
        packageGroup.add(scanBeam);

        // D. Floating Cyan OCR Particles
        const particleGeo = new THREE.BufferGeometry();
        const particleCount = 40;
        const posArray = new Float32Array(particleCount * 3);

        for (let i = 0; i < particleCount * 3; i += 3) {
            posArray[i] = (Math.random() - 0.5) * 3;
            posArray[i + 1] = (Math.random() - 0.5) * 3;
            posArray[i + 2] = (Math.random() - 0.5) * 2;
        }

        particleGeo.setAttribute('position', new THREE.BufferAttribute(posArray, 3));
        const particleMat = new THREE.PointsMaterial({
            size: 0.04,
            color: 0x22d3ee,
            transparent: true,
            opacity: 0.6
        });
        particleSystem = new THREE.Points(particleGeo, particleMat);
        packageGroup.add(particleSystem);

        scene.add(packageGroup);
    }

    // ----------------------------------------------------
    // ANIMATION & BEAM SWEEP LOOP
    // ----------------------------------------------------
    function animateScanner() {
        if (!isWebGLEnabled) return;
        requestAnimationFrame(animateScanner);

        const time = clock.getElapsedTime();

        if (packageGroup) {
            // Idle Floating & Slow Rotation
            packageGroup.position.y = Math.sin(time * 1.5) * 0.08;
            
            if (isScanning) {
                // Slower rotation during active scan
                packageGroup.rotation.y = Math.sin(time * 0.5) * 0.15;
            } else {
                packageGroup.rotation.y = time * 0.3;
            }
        }

        // Active Scanning Beam Top-to-Bottom Sweep Animation
        if (isScanning && scanBeam) {
            scanBeam.position.y += beamDirection * 0.035;

            if (scanBeam.position.y <= -1.2) {
                beamDirection = 1;
            } else if (scanBeam.position.y >= 1.2) {
                beamDirection = -1;
            }

            // Synchronize point light with scan beam position
            if (scanLight) {
                scanLight.position.y = scanBeam.position.y;
            }
        }

        // Particle floating
        if (particleSystem) {
            particleSystem.rotation.y = time * 0.2;
        }

        renderer.render(scene, camera);
    }

    // ----------------------------------------------------
    // PHASE-BY-PHASE SCANNER SEQUENCE
    // ----------------------------------------------------
    window.startThreeJsScanSequence = function () {
        isScanning = true;
        scanAnimationPhase = 1;

        // Trigger Robot State to Thinking
        if (typeof window.setRobotState === 'function') {
            window.setRobotState('thinking');
        }

        const statusOverlay = document.getElementById('scannerStatusOverlay');
        const statusText = document.getElementById('scannerStatusText');

        // Phase 1: Initializing
        updatePipelineStep(1);
        if (statusText) statusText.textContent = 'Initializing AI Inspection...';

        setTimeout(() => {
            // Phase 2: Image Analysis
            scanAnimationPhase = 2;
            updatePipelineStep(2);
            if (statusText) statusText.textContent = 'Analyzing package image & preprocessing OpenCV contrast...';
        }, 1200);

        setTimeout(() => {
            // Phase 3: OCR Extraction
            scanAnimationPhase = 3;
            updatePipelineStep(3);
            if (statusText) statusText.textContent = 'Extracting label declarations (MRP, Net Qty, Mfg Date, Packer)...';
            showFloatingOcrTags(false); // Show scanning tags
        }, 2400);

        setTimeout(() => {
            // Phase 4: Compliance Check
            scanAnimationPhase = 4;
            updatePipelineStep(4);
            if (statusText) statusText.textContent = 'Checking Legal Metrology Act 2009 statutory rules & RAG...';
            updatePipelineStep(5);
        }, 3600);
    };

    function updatePipelineStep(stepNum) {
        for (let i = 1; i <= 6; i++) {
            const step = document.getElementById(`step-${i}`);
            if (step) {
                if (i < stepNum) {
                    step.className = 'pipeline-step completed';
                } else if (i === stepNum) {
                    step.className = 'pipeline-step active';
                } else {
                    step.className = 'pipeline-step';
                }
            }
        }
    }

    function showFloatingOcrTags(isFinalResult, data) {
        const tags = [
            { id: 'tag-mrp', text: data ? `MRP: ${data.mrp || '₹110'}` : '🔍 MRP Declaration', status: data && data.mrp != 'Missing' ? 'success' : 'warning' },
            { id: 'tag-netqty', text: data ? `Net Qty: ${data.net_qty || '400 g'}` : '🔍 Net Quantity', status: data && data.net_qty != 'Missing' ? 'success' : 'warning' },
            { id: 'tag-mfg', text: data ? `Packer: ${data.manufacturer ? data.manufacturer.substring(0, 16) + '...' : 'Verified'}` : '🔍 Packer Address', status: data && data.manufacturer != 'Missing' ? 'success' : 'danger' },
            { id: 'tag-mfgdate', text: data ? `Mfg Date: ${data.mfg_date || '08/2026'}` : '🔍 Packing Date', status: data && data.mfg_date != 'Missing' ? 'success' : 'danger' },
            { id: 'tag-care', text: data ? `Helpline: ${data.consumer_care ? 'Verified' : 'Missing'}` : '🔍 Consumer Care', status: data && data.consumer_care != 'Missing' ? 'success' : 'warning' }
        ];

        tags.forEach((t, idx) => {
            setTimeout(() => {
                const tagElem = document.getElementById(t.id);
                if (tagElem) {
                    tagElem.textContent = t.text;
                    tagElem.className = `ocr-field-tag active tag-${t.status}`;
                }
            }, idx * 180);
        });
    }

    // ----------------------------------------------------
    // CHECK SERVER-RENDERED SCAN RESULT ON PAGE LOAD
    // ----------------------------------------------------
    function checkPageRenderedResult() {
        const resultCard = document.querySelector('.scan-result-card');
        const scannerContainer = document.getElementById('threeScannerContainer');
        if (!resultCard || !scannerContainer) return;

        // Read result values from data attributes or DOM
        const statusText = document.getElementById('scannerStatusText');
        const verdictOverlay = document.getElementById('scannerVerdictOverlay');
        const verdictTitle = document.getElementById('verdictTitle');
        const verdictSubtitle = document.getElementById('verdictSubtitle');

        // Extract scan attributes
        const statusBadge = resultCard.querySelector('.result-header .badge:last-of-type');
        const statusStr = statusBadge ? statusBadge.textContent.trim() : '✅ Compliant';

        // Extract OCR fields from table rows
        const commodityElem = resultCard.querySelector('tr:nth-child(1) td:nth-child(2)');
        const mrpElem = resultCard.querySelector('tr:nth-child(2) td:nth-child(2)');
        const qtyElem = resultCard.querySelector('tr:nth-child(3) td:nth-child(2)');
        const dateElem = resultCard.querySelector('tr:nth-child(4) td:nth-child(2)');
        const mfgElem = resultCard.querySelector('tr:nth-child(5) td:nth-child(2)');
        const careElem = resultCard.querySelector('tr:nth-child(6) td:nth-child(2)');

        const data = {
            mrp: mrpElem ? mrpElem.textContent.trim() : '₹110',
            net_qty: qtyElem ? qtyElem.textContent.trim() : '400 g',
            mfg_date: dateElem ? dateElem.textContent.trim() : '08/2026',
            manufacturer: mfgElem ? mfgElem.textContent.trim() : 'Haldiram Snacks Pvt Ltd',
            consumer_care: careElem ? careElem.textContent.trim() : 'Verified'
        };

        // Complete scanning sequence visually
        isScanning = false;
        updatePipelineStep(6);

        if (statusText) statusText.textContent = `Audit Complete — Status: ${statusStr}`;

        // Show floating OCR field tags with extracted data
        showFloatingOcrTags(true, data);

        // Display Verdict Overlay Badge
        if (verdictOverlay && verdictTitle && verdictSubtitle) {
            verdictTitle.textContent = statusStr.includes('Compliant') ? '✓ STATUTORY COMPLIANT' : (statusStr.includes('Violation') ? '❌ POTENTIAL VIOLATION' : '⚠️ MANUAL REVIEW REQUIRED');
            verdictSubtitle.textContent = statusStr.includes('Compliant') ? 'All mandatory Rule 6(1) label declarations verified.' : 'Discrepancies flagged under Legal Metrology Act 2009.';
            
            if (statusStr.includes('Violation')) {
                verdictOverlay.className = 'scanner-verdict-overlay active verdict-violation';
                if (typeof window.setRobotState === 'function') window.setRobotState('warning');
            } else if (statusStr.includes('Compliant')) {
                verdictOverlay.className = 'scanner-verdict-overlay active';
                if (typeof window.setRobotState === 'function') window.setRobotState('success');
            } else {
                verdictOverlay.className = 'scanner-verdict-overlay active verdict-review';
                if (typeof window.setRobotState === 'function') window.setRobotState('thinking');
            }
        }
    }

    // ----------------------------------------------------
    // FORM SUBMISSION INTERVENTION
    // ----------------------------------------------------
    function setupFormIntervention() {
        const scanForm = document.getElementById('scanForm');
        if (!scanForm) return;

        scanForm.addEventListener('submit', (e) => {
            // Trigger 3D scanner visual sequence when audit form is submitted
            if (typeof window.startThreeJsScanSequence === 'function') {
                window.startThreeJsScanSequence();
            }
        });
    }

})();
