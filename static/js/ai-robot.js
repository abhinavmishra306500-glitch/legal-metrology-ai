/* =========================================================
   LEGALMETRIX THREE.JS 3D AI ROBOT & CHATBOT ENGINE
   ========================================================= */

(function () {
    let scene, camera, renderer;
    let robotGroup, robotHead, robotBody, leftEye, rightEye, chestCore, antennaTip, hoverRing;
    let clock = new THREE.Clock();
    
    // Interaction & State Variables
    let currentRobotState = 'idle';
    let stateTimeout = null;
    let targetMouseX = 0;
    let targetMouseY = 0;
    let currentMouseX = 0;
    let currentMouseY = 0;
    let isWebGLEnabled = true;
    let isAnimating = true;

    // Base materials for states
    let eyeMaterial, chestMaterial, antennaMaterial, bodyMaterial;

    // Initialize 3D Robot Assistant when DOM is ready
    document.addEventListener('DOMContentLoaded', () => {
        initThreeJsRobot();
        setupMouseTracking();
        setupVisibilityListener();
    });

    function initThreeJsRobot() {
        const container = document.getElementById('aiRobotContainer');
        const canvas = document.getElementById('aiRobotCanvas');
        const fallback = document.getElementById('aiRobotFallback');

        if (!container || !canvas) return;

        // 1. WebGL Support Verification
        try {
            renderer = new THREE.WebGLRenderer({
                canvas: canvas,
                alpha: true,
                antialias: true,
                powerPreference: 'high-performance'
            });
        } catch (e) {
            console.warn('WebGL not available. Enabling fallback 2D robot avatar.', e);
            if (canvas) canvas.style.display = 'none';
            if (fallback) fallback.style.display = 'flex';
            isWebGLEnabled = false;
            return;
        }

        const width = container.clientWidth || 140;
        const height = container.clientHeight || 160;

        renderer.setSize(width, height);
        renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));

        // 2. Scene & Camera Setup
        scene = new THREE.Scene();
        camera = new THREE.PerspectiveCamera(40, width / height, 0.1, 100);
        camera.position.set(0, 0.4, 4.5);

        // 3. Lighting Setup
        const ambientLight = new THREE.AmbientLight(0xffffff, 0.8);
        scene.add(ambientLight);

        const dirLight = new THREE.DirectionalLight(0x06b6d4, 1.4);
        dirLight.position.set(2, 4, 3);
        scene.add(dirLight);

        const pointLight = new THREE.PointLight(0xa5f3fc, 1.2, 5);
        pointLight.position.set(0, 0.8, 2);
        scene.add(pointLight);

        // 4. Build Procedural 3D Futuristic Robot Mesh
        createFuturisticRobotMesh();

        // 5. Start Animation Loop
        animate();
    }

    function createFuturisticRobotMesh() {
        robotGroup = new THREE.Group();

        // Shared Materials matching Metallic Titanium Gray Theme
        bodyMaterial = new THREE.MeshStandardMaterial({
            color: 0x94a3b8, // Titanium Gray Metallic
            metalness: 0.85,
            roughness: 0.2,
            flatShading: false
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

        // ----------------------------------------------------
        // A. HEAD ASSEMBLY
        // ----------------------------------------------------
        robotHead = new THREE.Group();
        
        // Head Dome
        const headGeo = new THREE.SphereGeometry(0.55, 32, 24);
        const headMesh = new THREE.Mesh(headGeo, bodyMaterial);
        robotHead.add(headMesh);

        // Visor / Faceplate Cutout
        const visorGeo = new THREE.CylinderGeometry(0.48, 0.48, 0.25, 32, 1, false, 0, Math.PI);
        const visorMat = new THREE.MeshStandardMaterial({
            color: 0x0f172a,
            metalness: 0.9,
            roughness: 0.1
        });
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

        // Earpieces / Side Sensors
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

        // ----------------------------------------------------
        // B. BODY / TORSO ASSEMBLY
        // ----------------------------------------------------
        robotBody = new THREE.Group();

        // Compact Metallic Body
        const torsoGeo = new THREE.CylinderGeometry(0.42, 0.28, 0.65, 24);
        const torsoMesh = new THREE.Mesh(torsoGeo, bodyMaterial);
        robotBody.add(torsoMesh);

        // Chest Core Emblem / Glowing Reactor
        const coreGeo = new THREE.TorusGeometry(0.12, 0.035, 16, 32);
        chestCore = new THREE.Mesh(coreGeo, chestMaterial);
        chestCore.position.set(0, 0.08, 0.38);
        robotBody.add(chestCore);

        // Floating Arm Pods
        const armGeo = new THREE.SphereGeometry(0.12, 16, 16);
        const leftArm = new THREE.Mesh(armGeo, accentMetalMaterial);
        leftArm.position.set(-0.48, 0.05, 0);
        
        const rightArm = new THREE.Mesh(armGeo, accentMetalMaterial);
        rightArm.position.set(0.48, 0.05, 0);

        robotBody.add(leftArm);
        robotBody.add(rightArm);

        robotBody.position.set(0, -0.25, 0);
        robotGroup.add(robotBody);

        // ----------------------------------------------------
        // C. HOVERING ENERGY RING BASE
        // ----------------------------------------------------
        const ringGeo = new THREE.TorusGeometry(0.35, 0.025, 16, 32);
        const ringMat = new THREE.MeshStandardMaterial({
            color: 0x06b6d4,
            emissive: 0x22d3ee,
            emissiveIntensity: 0.7,
            transparent: true,
            opacity: 0.75
        });
        hoverRing = new THREE.Mesh(ringGeo, ringMat);
        hoverRing.rotation.x = Math.PI / 2;
        hoverRing.position.set(0, -0.75, 0);
        robotGroup.add(hoverRing);

        scene.add(robotGroup);
    }

    // ----------------------------------------------------
    // ANIMATION & STATE LOOP
    // ----------------------------------------------------
    function animate() {
        if (!isAnimating || !isWebGLEnabled) return;

        requestAnimationFrame(animate);

        const time = clock.getElapsedTime();

        // 1. Mouse Cursor Smooth Head Tracking (Interpolation / Lerp)
        currentMouseX += (targetMouseX - currentMouseX) * 0.06;
        currentMouseY += (targetMouseY - currentMouseY) * 0.06;

        if (robotHead) {
            robotHead.rotation.y = currentMouseX * 0.45;
            robotHead.rotation.x = currentMouseY * 0.3;
        }

        // 2. Hover Ring Rotation
        if (hoverRing) {
            hoverRing.rotation.z = time * 0.8;
        }

        // 3. State Behavior Animation Logic
        if (currentRobotState === 'idle') {
            // Smooth 3D floating & drifting motion around its local area
            robotGroup.position.y = Math.sin(time * 1.6) * 0.1;
            robotGroup.position.x = Math.sin(time * 0.9) * 0.2;
            robotGroup.position.z = Math.cos(time * 0.7) * 0.12;

            robotGroup.rotation.y = Math.sin(time * 0.6) * 0.12;
            robotGroup.rotation.z = Math.sin(time * 0.8) * 0.05;

            // Gentle antenna pulse
            antennaTip.material.emissiveIntensity = 0.5 + Math.sin(time * 3) * 0.4;
            eyeMaterial.emissiveIntensity = 0.8 + Math.sin(time * 2) * 0.2;
        } 
        else if (currentRobotState === 'thinking') {
            // Active floating & banking float motion
            robotGroup.position.y = Math.sin(time * 3.5) * 0.12;
            robotGroup.position.x = Math.sin(time * 2.0) * 0.25;
            robotGroup.rotation.y = Math.sin(time * 2.5) * 0.2;
            if (robotHead) robotHead.rotation.z = Math.sin(time * 4) * 0.1;

            // Fast pulsing antenna & eyes
            antennaTip.material.emissiveIntensity = 0.3 + Math.abs(Math.sin(time * 10)) * 1.2;
            eyeMaterial.emissiveIntensity = 0.4 + Math.abs(Math.sin(time * 8)) * 1.0;
        } 
        else if (currentRobotState === 'responding') {
            // Cheerful vertical bounce
            robotGroup.position.y = Math.abs(Math.sin(time * 5)) * 0.15;
            eyeMaterial.emissiveIntensity = 1.4;
            antennaTip.material.emissiveIntensity = 1.2;
        } 
        else if (currentRobotState === 'warning') {
            // Head shake & warning alert pulse
            if (robotHead) robotHead.rotation.z = Math.sin(time * 12) * 0.12;
            antennaTip.material.emissiveIntensity = 1.5;
            eyeMaterial.emissiveIntensity = 1.5;
        } 
        else if (currentRobotState === 'success') {
            // Double positive bounce & bright glow
            robotGroup.position.y = Math.abs(Math.sin(time * 6)) * 0.18;
            eyeMaterial.emissiveIntensity = 1.5;
            antennaTip.material.emissiveIntensity = 1.5;
        }

        renderer.render(scene, camera);
    }

    // ----------------------------------------------------
    // MOUSE & VISIBILITY LISTENERS
    // ----------------------------------------------------
    function setupMouseTracking() {
        window.addEventListener('mousemove', (e) => {
            // Convert to normalized coordinates [-1, 1]
            targetMouseX = (e.clientX / window.innerWidth) * 2 - 1;
            targetMouseY = -(e.clientY / window.innerHeight) * 2 + 1;
        });

        // Window Resize Handling
        window.addEventListener('resize', () => {
            const container = document.getElementById('aiRobotContainer');
            if (!container || !renderer || !camera) return;
            const width = container.clientWidth || 140;
            const height = container.clientHeight || 160;
            camera.aspect = width / height;
            camera.updateProjectionMatrix();
            renderer.setSize(width, height);
        });
    }

    function setupVisibilityListener() {
        document.addEventListener('visibilitychange', () => {
            isAnimating = !document.hidden;
            if (isAnimating && isWebGLEnabled) {
                clock.start();
                animate();
            }
        });
    }

    // ----------------------------------------------------
    // GLOBAL ROBOT STATE CONTROLLER
    // ----------------------------------------------------
    window.setRobotState = function (state) {
        currentRobotState = state;
        const badge = document.getElementById('aiRobotBadge');
        const badgeText = document.getElementById('aiRobotBadgeText');

        if (stateTimeout) clearTimeout(stateTimeout);

        if (!badge || !badgeText) return;

        // Reset badge classes
        badge.className = 'ai-robot-badge';

        if (state === 'thinking') {
            badge.classList.add('state-thinking');
            badgeText.textContent = '🤖 Thinking...';
        } else if (state === 'responding') {
            badge.classList.add('state-responding');
            badgeText.textContent = '💬 Responding...';
            stateTimeout = setTimeout(() => window.setRobotState('idle'), 2500);
        } else if (state === 'warning') {
            badge.classList.add('state-warning');
            badgeText.textContent = '⚠️ Rule Alert';
            setMaterialColor(0xef4444); // Red Emissive
            stateTimeout = setTimeout(() => {
                resetMaterialColor();
                window.setRobotState('idle');
            }, 3000);
        } else if (state === 'success') {
            badge.classList.add('state-success');
            badgeText.textContent = '✅ Verified!';
            setMaterialColor(0x10b981); // Emerald Emissive
            stateTimeout = setTimeout(() => {
                resetMaterialColor();
                window.setRobotState('idle');
            }, 2500);
        } else {
            badgeText.textContent = 'LegalMetrix AI';
        }
    };

    function setMaterialColor(hexColor) {
        if (eyeMaterial) {
            eyeMaterial.color.setHex(hexColor);
            eyeMaterial.emissive.setHex(hexColor);
        }
        if (antennaMaterial) {
            antennaMaterial.color.setHex(hexColor);
            antennaMaterial.emissive.setHex(hexColor);
        }
    }

    function resetMaterialColor() {
        if (eyeMaterial) {
            eyeMaterial.color.setHex(0x06b6d4);
            eyeMaterial.emissive.setHex(0xa5f3fc);
        }
        if (antennaMaterial) {
            antennaMaterial.color.setHex(0x06b6d4);
            antennaMaterial.emissive.setHex(0x38bdf8);
        }
    }

    // ----------------------------------------------------
    // CLICK INTERACTION & CHAT TOGGLE
    // ----------------------------------------------------
    window.onRobotClick = function (e) {
        e.stopPropagation();
        toggleAiChat();

        // Bounce effect state
        window.setRobotState('responding');
        
        // Focus input box
        setTimeout(() => {
            const input = document.getElementById('aiChatInput');
            if (input) input.focus();
        }, 200);
    };

    window.toggleAiChat = function (forceOpen) {
        const chatPanel = document.getElementById('aiChatPanel');
        if (!chatPanel) return;

        if (forceOpen === true) {
            chatPanel.classList.add('active');
        } else if (forceOpen === false) {
            chatPanel.classList.remove('active');
        } else {
            chatPanel.classList.toggle('active');
        }
    };

    // ----------------------------------------------------
    // CHATBOT RAG + OLLAMA API INTEGRATION
    // ----------------------------------------------------
    window.sendQuickPrompt = function (promptText) {
        const input = document.getElementById('aiChatInput');
        if (input) {
            input.value = promptText;
            window.handleAiChatSubmit(new Event('submit'));
        }
    };

    window.handleAiChatSubmit = function (e) {
        if (e) e.preventDefault();

        const input = document.getElementById('aiChatInput');
        const messagesContainer = document.getElementById('aiChatMessages');
        if (!input || !messagesContainer) return;

        const userMsg = input.value.strip ? input.value.strip() : input.value.trim();
        if (!userMsg) return;

        // 1. Render User Message
        appendMessage('user', userMsg);
        input.value = '';

        // 2. Set Robot State to Thinking
        window.setRobotState('thinking');

        // 3. Show Typing Indicator
        const typingElem = document.createElement('div');
        typingElem.className = 'ai-typing-indicator';
        typingElem.id = 'aiTypingIndicator';
        typingElem.innerHTML = '<div class="ai-dot"></div><div class="ai-dot"></div><div class="ai-dot"></div>';
        messagesContainer.appendChild(typingElem);
        messagesContainer.scrollTop = messagesContainer.scrollHeight;

        // 4. Send Message to RAG Chat API Endpoint (/api/chat)
        fetch('/api/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message: userMsg })
        })
        .then(res => res.json())
        .then(data => {
            // Remove typing indicator
            const indicator = document.getElementById('aiTypingIndicator');
            if (indicator) indicator.remove();

            const botReply = data.response || data.reply || data.answer || "I have analyzed your query against the Legal Metrology Act & Packaged Commodities Rules 2011.";
            
            appendMessage('bot', botReply);

            // Determine robot reaction state based on response content
            if (botReply.toLowerCase().includes('violation') || botReply.toLowerCase().includes('offense') || botReply.toLowerCase().includes('penalty')) {
                window.setRobotState('warning');
            } else if (botReply.toLowerCase().includes('compliant') || botReply.toLowerCase().includes('verified') || botReply.toLowerCase().includes('passed')) {
                window.setRobotState('success');
            } else {
                window.setRobotState('responding');
            }
        })
        .catch(err => {
            console.error('AI Chat Error:', err);
            const indicator = document.getElementById('aiTypingIndicator');
            if (indicator) indicator.remove();

            // Local RAG Guidance Fallback
            let fallbackReply = "Based on Rule 6(1) of Legal Metrology (Packaged Commodities) Rules 2011, all packaged goods must declare Commodity Name, Net Qty, MRP (Incl. of all taxes), Mfg/Packing Date (MM/YYYY), Packer Name & Address, and Customer Care Helpline.";
            appendMessage('bot', fallbackReply);
            window.setRobotState('responding');
        });
    };

    function appendMessage(sender, text) {
        const messagesContainer = document.getElementById('aiChatMessages');
        if (!messagesContainer) return;

        const msgDiv = document.createElement('div');
        msgDiv.className = `ai-msg ${sender}`;
        msgDiv.innerHTML = text.replace(/\n/g, '<br>');

        messagesContainer.appendChild(msgDiv);
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
    }

})();
