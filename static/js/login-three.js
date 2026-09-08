/* =========================================================
   LEGALMETRIX THREE.JS 3D LOGIN ENVIRONMENT & FLYING ROBOT
   ========================================================= */

(function () {
    let scene, camera, renderer;
    let robotGroup, robotHead, leftEye, rightEye, antennaTip, chestCore, hoverRing;
    let eyeMaterial, antennaMaterial, chestMaterial;
    let complianceObject, complianceScanBeam;
    let particleSystem;
    let clock = new THREE.Clock();

    // Flight & Interaction State
    let targetMouseX = 0, targetMouseY = 0;
    let currentMouseX = 0, currentMouseY = 0;
    let isRobotSpeedAccelerated = false;
    let isWebGLEnabled = true;
    let isAnimating = true;

    document.addEventListener('DOMContentLoaded', () => {
        const canvas = document.getElementById('login3dCanvas');
        if (!canvas) return; // ONLY initialize on login page

        initLoginThreeScene(canvas);
        setupLoginMouseEvents();
        setupFormInteractions();
        setupVisibilityListener();
    });

    function initLoginThreeScene(canvas) {
        const container = document.getElementById('login3dCanvasContainer');
        if (!container || !canvas) return;

        // 1. WebGL Support Check
        try {
            renderer = new THREE.WebGLRenderer({
                canvas: canvas,
                alpha: true,
                antialias: true,
                powerPreference: 'high-performance'
            });
        } catch (e) {
            console.warn('WebGL unavailable on login page. Falling back to CSS gradient.', e);
            if (container) container.style.display = 'none';
            isWebGLEnabled = false;
            return;
        }

        const width = window.innerWidth;
        const height = window.innerHeight;

        renderer.setSize(width, height);
        renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));

        // 2. Scene & Perspective Camera
        scene = new THREE.Scene();
        scene.fog = new THREE.FogExp2(0x0f172a, 0.06);

        camera = new THREE.PerspectiveCamera(45, width / height, 0.1, 100);
        camera.position.set(0, 0, 7.5);

        // 3. Lighting Setup
        const ambientLight = new THREE.AmbientLight(0xffffff, 0.7);
        scene.add(ambientLight);

        const dirLight = new THREE.DirectionalLight(0x06b6d4, 1.5);
        dirLight.position.set(4, 6, 5);
        scene.add(dirLight);

        const pointLight = new THREE.PointLight(0xa5f3fc, 1.4, 8);
        pointLight.position.set(0, 2, 4);
        scene.add(pointLight);

        // 4. Construct 3D Elements
        createFloatingParticles();
        createGlowingGridFloor();
        create3DComplianceObject();
        createExistingRobotMesh();

        // 5. Start Animation Loop
        animateLoginScene();

        // Window Resize Listener
        window.addEventListener('resize', () => {
            if (!renderer || !camera) return;
            const w = window.innerWidth;
            const h = window.innerHeight;
            camera.aspect = w / h;
            camera.updateProjectionMatrix();
            renderer.setSize(w, h);
        });
    }

    // ----------------------------------------------------
    // A. 3D BACKGROUND PARTICLES & GRID
    // ----------------------------------------------------
    function createFloatingParticles() {
        const count = 120;
        const geo = new THREE.BufferGeometry();
        const positions = new Float32Array(count * 3);

        for (let i = 0; i < count * 3; i += 3) {
            positions[i] = (Math.random() - 0.5) * 16;
            positions[i + 1] = (Math.random() - 0.5) * 12;
            positions[i + 2] = (Math.random() - 0.5) * 10 - 2;
        }

        geo.setAttribute('position', new THREE.BufferAttribute(positions, 3));

        const mat = new THREE.PointsMaterial({
            size: 0.06,
            color: 0x06b6d4,
            transparent: true,
            opacity: 0.7
        });

        particleSystem = new THREE.Points(geo, mat);
        scene.add(particleSystem);
    }

    function createGlowingGridFloor() {
        const grid = new THREE.GridHelper(24, 24, 0x06b6d4, 0x1e293b);
        grid.position.y = -4.2;
        grid.material.opacity = 0.35;
        grid.material.transparent = true;
        scene.add(grid);
    }

    // ----------------------------------------------------
    // B. 3D COMPLIANCE OBJECT (HOLOGRAPHIC PACKAGE)
    // ----------------------------------------------------
    function create3DComplianceObject() {
        complianceObject = new THREE.Group();

        const boxGeo = new THREE.BoxGeometry(1.3, 1.8, 0.5);
        const boxMat = new THREE.MeshStandardMaterial({
            color: 0x0f172a,
            metalness: 0.85,
            roughness: 0.25,
            transparent: true,
            opacity: 0.85
        });

        const boxMesh = new THREE.Mesh(boxGeo, boxMat);
        complianceObject.add(boxMesh);

        // Glowing Edges
        const edgesGeo = new THREE.EdgesGeometry(boxGeo);
        const edgesMat = new THREE.LineBasicMaterial({ color: 0x06b6d4, linewidth: 2 });
        const wireframe = new THREE.LineSegments(edgesGeo, edgesMat);
        complianceObject.add(wireframe);

        // Scanning Light Beam
        const beamGeo = new THREE.PlaneGeometry(1.8, 0.06);
        const beamMat = new THREE.MeshStandardMaterial({
            color: 0x06b6d4,
            emissive: 0xa5f3fc,
            emissiveIntensity: 1.5,
            side: THREE.DoubleSide,
            transparent: true,
            opacity: 0.9
        });
        complianceScanBeam = new THREE.Mesh(beamGeo, beamMat);
        complianceScanBeam.position.set(0, 0.9, 0.28);
        complianceObject.add(complianceScanBeam);

        // Position in upper background (does not cover login panel)
        complianceObject.position.set(3.2, 1.4, -2.0);
        scene.add(complianceObject);
    }

    // ----------------------------------------------------
    // C. REUSING EXACT 3D ROBOT MESH & MATERIALS
    // ----------------------------------------------------
    function createExistingRobotMesh() {
        robotGroup = new THREE.Group();

        const bodyMaterial = new THREE.MeshStandardMaterial({
            color: 0x94a3b8, // Titanium Gray Metallic
            metalness: 0.85,
            roughness: 0.2
        });

        const accentMetalMaterial = new THREE.MeshStandardMaterial({
            color: 0x475569, // Dark Slate Steel Accent
            metalness: 0.9,
            roughness: 0.25
        });

        eyeMaterial = new THREE.MeshStandardMaterial({
            color: 0x06b6d4,
            emissive: 0xa5f3fc,
            emissiveIntensity: 0.9,
            roughness: 0.1
        });

        chestMaterial = new THREE.MeshStandardMaterial({
            color: 0x0284c7,
            emissive: 0x06b6d4,
            emissiveIntensity: 0.8
        });

        antennaMaterial = new THREE.MeshStandardMaterial({
            color: 0x06b6d4,
            emissive: 0x38bdf8,
            emissiveIntensity: 0.9
        });

        // 1. Head Assembly
        robotHead = new THREE.Group();
        const headGeo = new THREE.SphereGeometry(0.55, 32, 24);
        const headMesh = new THREE.Mesh(headGeo, bodyMaterial);
        robotHead.add(headMesh);

        // Visor
        const visorGeo = new THREE.CylinderGeometry(0.48, 0.48, 0.25, 32, 1, false, 0, Math.PI);
        const visorMat = new THREE.MeshStandardMaterial({ color: 0x0f172a, metalness: 0.9, roughness: 0.1 });
        const visorMesh = new THREE.Mesh(visorGeo, visorMat);
        visorMesh.rotation.y = Math.PI / 2;
        visorMesh.position.set(0, 0.05, 0.1);
        robotHead.add(visorMesh);

        // Glowing Digital Eyes
        const eyeGeo = new THREE.SphereGeometry(0.09, 16, 16);
        leftEye = new THREE.Mesh(eyeGeo, eyeMaterial);
        leftEye.position.set(-0.18, 0.06, 0.5);
        rightEye = new THREE.Mesh(eyeGeo, eyeMaterial);
        rightEye.position.set(0.18, 0.06, 0.5);
        robotHead.add(leftEye);
        robotHead.add(rightEye);

        // Earpieces
        const earGeo = new THREE.CylinderGeometry(0.1, 0.1, 0.08, 16);
        const leftEar = new THREE.Mesh(earGeo, accentMetalMaterial);
        leftEar.rotation.z = Math.PI / 2;
        leftEar.position.set(-0.56, 0.05, 0);
        const rightEar = new THREE.Mesh(earGeo, accentMetalMaterial);
        rightEar.rotation.z = Math.PI / 2;
        rightEar.position.set(0.56, 0.05, 0);
        robotHead.add(leftEar);
        robotHead.add(rightEar);

        // Antenna Sensor Top
        const antStemGeo = new THREE.CylinderGeometry(0.02, 0.03, 0.22, 12);
        const antStem = new THREE.Mesh(antStemGeo, accentMetalMaterial);
        antStem.position.set(0, 0.62, 0);
        robotHead.add(antStem);

        const antTipGeo = new THREE.SphereGeometry(0.06, 16, 16);
        antennaTip = new THREE.Mesh(antTipGeo, antennaMaterial);
        antennaTip.position.set(0, 0.75, 0);
        robotHead.add(antennaTip);

        robotHead.position.set(0, 0.45, 0);
        robotGroup.add(robotHead);

        // 2. Torso Assembly
        const robotBody = new THREE.Group();
        const torsoGeo = new THREE.CylinderGeometry(0.42, 0.28, 0.65, 24);
        const torsoMesh = new THREE.Mesh(torsoGeo, bodyMaterial);
        robotBody.add(torsoMesh);

        // Chest Core Reactor
        const coreGeo = new THREE.TorusGeometry(0.12, 0.035, 16, 32);
        chestCore = new THREE.Mesh(coreGeo, chestMaterial);
        chestCore.position.set(0, 0.08, 0.38);
        robotBody.add(chestCore);

        // Arm Pods
        const armGeo = new THREE.SphereGeometry(0.12, 16, 16);
        const leftArm = new THREE.Mesh(armGeo, accentMetalMaterial);
        leftArm.position.set(-0.48, 0.05, 0);
        const rightArm = new THREE.Mesh(armGeo, accentMetalMaterial);
        rightArm.position.set(0.48, 0.05, 0);
        robotBody.add(leftArm);
        robotBody.add(rightArm);

        robotBody.position.set(0, -0.25, 0);
        robotGroup.add(robotBody);

        // 3. Hovering Energy Ring
        const ringGeo = new THREE.TorusGeometry(0.35, 0.025, 16, 32);
        const ringMat = new THREE.MeshStandardMaterial({
            color: 0x06b6d4,
            emissive: 0x22d3ee,
            emissiveIntensity: 0.75,
            transparent: true,
            opacity: 0.75
        });
        hoverRing = new THREE.Mesh(ringGeo, ringMat);
        hoverRing.rotation.x = Math.PI / 2;
        hoverRing.position.set(0, -0.75, 0);
        robotGroup.add(hoverRing);

        // Initial Position
        robotGroup.position.set(-2.8, 1.0, 0);
        scene.add(robotGroup);
    }

    // ----------------------------------------------------
    // D. ANIMATION LOOP & SMOOTH 3D FLIGHT PATH
    // ----------------------------------------------------
    function animateLoginScene() {
        if (!isAnimating || !isWebGLEnabled) return;
        requestAnimationFrame(animateLoginScene);

        const time = clock.getElapsedTime();
        const speedMult = isRobotSpeedAccelerated ? 1.8 : 1.0;
        const flightTime = time * 0.4 * speedMult;

        // 1. Mouse Camera Parallax (Smooth Lerp)
        currentMouseX += (targetMouseX - currentMouseX) * 0.05;
        currentMouseY += (targetMouseY - currentMouseY) * 0.05;

        if (camera) {
            camera.position.x = currentMouseX * 0.45;
            camera.position.y = currentMouseY * 0.3;
            camera.lookAt(0, 0, 0);
        }

        // 2. Predefined Smooth 3D Flight Curve Around Login Form
        if (robotGroup) {
            // Sweeps around left, top, right, and upper background
            robotGroup.position.x = Math.sin(flightTime) * 3.4;
            robotGroup.position.y = Math.cos(flightTime * 1.4) * 1.6 + 0.3;
            robotGroup.position.z = Math.sin(flightTime * 0.7) * 1.2 - 0.2;

            // Realistic Flight Tilting & Yaw Rotation
            robotGroup.rotation.y = Math.sin(flightTime * 0.7) * 0.45;
            robotGroup.rotation.z = Math.cos(flightTime) * 0.12;

            // Head subtle tracking
            if (robotHead) {
                robotHead.rotation.y = currentMouseX * 0.5;
                robotHead.rotation.x = currentMouseY * 0.3;
            }
        }

        // 3. Hover Ring & Antenna Pulsing
        if (hoverRing) hoverRing.rotation.z = time * 1.2;
        if (antennaTip) antennaTip.material.emissiveIntensity = 0.5 + Math.sin(time * 3) * 0.4;
        if (eyeMaterial) eyeMaterial.emissiveIntensity = 0.8 + Math.sin(time * 2) * 0.2;

        // 4. Compliance Object Rotation & Beam Sweep
        if (complianceObject) {
            complianceObject.rotation.y = time * 0.4;
            if (complianceScanBeam) {
                complianceScanBeam.position.y = Math.sin(time * 2.0) * 0.8;
            }
        }

        // 5. Background Particle Drift
        if (particleSystem) {
            particleSystem.rotation.y = time * 0.05;
        }

        renderer.render(scene, camera);
    }

    // ----------------------------------------------------
    // E. MOUSE & FORM FOCUS INTERACTION LISTENERS
    // ----------------------------------------------------
    function setupLoginMouseEvents() {
        window.addEventListener('mousemove', (e) => {
            targetMouseX = (e.clientX / window.innerWidth) * 2 - 1;
            targetMouseY = -(e.clientY / window.innerHeight) * 2 + 1;
        });
    }

    function setupFormInteractions() {
        const usernameInput = document.getElementById('usernameInput');
        const passwordInput = document.getElementById('passwordInput');
        const loginForm = document.getElementById('loginForm');
        const demoBtns = document.querySelectorAll('.btn-secondary');

        // Turn robot head toward panel when inputs are focused
        if (usernameInput) {
            usernameInput.addEventListener('focus', () => triggerRobotFocusReaction());
        }
        if (passwordInput) {
            passwordInput.addEventListener('focus', () => triggerRobotFocusReaction());
        }

        // Accelerate robot flight during real login submission
        if (loginForm) {
            loginForm.addEventListener('submit', () => triggerRobotLoginAccelerate());
        }

        demoBtns.forEach(btn => {
            btn.addEventListener('click', () => triggerRobotLoginAccelerate());
        });
    }

    function triggerRobotFocusReaction() {
        if (eyeMaterial) eyeMaterial.emissiveIntensity = 1.4;
        if (antennaMaterial) antennaMaterial.emissiveIntensity = 1.5;
        setTimeout(() => {
            if (eyeMaterial) eyeMaterial.emissiveIntensity = 0.9;
        }, 1500);
    }

    function triggerRobotLoginAccelerate() {
        isRobotSpeedAccelerated = true;
        if (eyeMaterial) eyeMaterial.emissiveIntensity = 1.8;
        if (antennaMaterial) antennaMaterial.emissiveIntensity = 2.0;
        setTimeout(() => {
            isRobotSpeedAccelerated = false;
        }, 3000);
    }

    function setupVisibilityListener() {
        document.addEventListener('visibilitychange', () => {
            isAnimating = !document.hidden;
            if (isAnimating && isWebGLEnabled) {
                clock.start();
                animateLoginScene();
            }
        });
    }

})();
