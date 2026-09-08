document.addEventListener("DOMContentLoaded", function () {
    console.log("LegalMetrix GovTech AI Engine initialized.");

    // ==========================================
    // 1. MOBILE NAVIGATION TOGGLE
    // ==========================================
    const mobileToggle = document.getElementById("mobileToggle");
    const navLinks = document.getElementById("navLinks");

    if (mobileToggle && navLinks) {
        mobileToggle.addEventListener("click", function () {
            navLinks.classList.toggle("show");
        });
    }

    // ==========================================
    // 2. INTERSECTION OBSERVER ENTRANCE ANIMATIONS (INTENSITY 6/10)
    // ==========================================
    const animatedElements = document.querySelectorAll(".hero, .stat-card, .scanner-card, .table-card, .form-card, .gov-hero-card");
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.style.opacity = "1";
                entry.target.style.transform = "translate3d(0, 0, 0)";
                observer.unobserve(entry.target);
            }
        });
    }, { threshold: 0.1 });

    animatedElements.forEach(el => {
        el.style.opacity = "0";
        el.style.transform = "translate3d(0, 14px, 0)";
        el.style.transition = "opacity 0.5s cubic-bezier(0.16, 1, 0.3, 1), transform 0.5s cubic-bezier(0.16, 1, 0.3, 1)";
        observer.observe(el);
    });

    // ==========================================
    // 3. ANIMATED NUMBER COUNTER EFFECT
    // ==========================================
    const counters = document.querySelectorAll(".number");
    counters.forEach(counter => {
        const text = counter.innerText.trim();
        const num = parseFloat(text.replace(/[^0-9\.]/g, ''));

        if (!isNaN(num) && num > 0) {
            let start = 0;
            const duration = 1000; // ms
            const stepTime = 20;
            const steps = duration / stepTime;
            const increment = num / steps;

            const timer = setInterval(() => {
                start += increment;
                if (start >= num) {
                    counter.innerText = text;
                    clearInterval(timer);
                } else {
                    const formatVal = text.includes('.') ? start.toFixed(1) : Math.floor(start);
                    counter.innerText = text.includes('%') ? formatVal + '%' : formatVal;
                }
            }, stepTime);
        }
    });

    // ==========================================
    // 4. BUTTON CLICK FEEDBACK
    // ==========================================
    const buttons = document.querySelectorAll(".btn");
    buttons.forEach(btn => {
        btn.addEventListener("click", function (e) {
            const ripple = document.createElement("span");
            const rect = btn.getBoundingClientRect();
            const x = e.clientX - rect.left;
            const y = e.clientY - rect.top;

            ripple.style.position = "absolute";
            ripple.style.left = `${x}px`;
            ripple.style.top = `${y}px`;
            ripple.style.width = "0px";
            ripple.style.height = "0px";
            ripple.style.background = "rgba(255, 255, 255, 0.25)";
            ripple.style.borderRadius = "50%";
            ripple.style.transform = "translate(-50%, -50%)";
            ripple.style.transition = "width 0.5s ease-out, height 0.5s ease-out, opacity 0.5s ease-out";

            btn.appendChild(ripple);

            setTimeout(() => {
                ripple.style.width = "240px";
                ripple.style.height = "240px";
                ripple.style.opacity = "0";
            }, 0);

            setTimeout(() => {
                ripple.remove();
            }, 500);
        });
    });

    // ==========================================
    // 5. FILE UPLOAD & DRAG DROP HANDLING
    // ==========================================
    const uploadArea = document.getElementById("uploadArea");
    const fileInput = document.getElementById("fileInput") || document.getElementById("file") || document.getElementById("productImage");
    const previewBox = document.getElementById("previewBox") || document.getElementById("preview");
    const previewImage = document.getElementById("previewImage");
    const fileNameSpan = document.getElementById("fileName");
    const btnRemove = document.getElementById("removeImage") || document.getElementById("btnRemove");

    if (uploadArea && fileInput) {
        uploadArea.addEventListener("click", function () {
            fileInput.click();
        });

        ['dragenter', 'dragover'].forEach(eventName => {
            uploadArea.addEventListener(eventName, function (e) {
                e.preventDefault();
                e.stopPropagation();
                uploadArea.classList.add('dragover');
            }, false);
        });

        ['dragleave', 'drop'].forEach(eventName => {
            uploadArea.addEventListener(eventName, function (e) {
                e.preventDefault();
                e.stopPropagation();
                uploadArea.classList.remove('dragover');
            }, false);
        });

        uploadArea.addEventListener('drop', function (e) {
            const dt = e.dataTransfer;
            const files = dt.files;

            if (files && files.length > 0) {
                fileInput.files = files;
                handleFileSelect(files[0]);
            }
        });

        fileInput.addEventListener("change", function () {
            if (this.files && this.files.length > 0) {
                handleFileSelect(this.files[0]);
            }
        });
    }

    function handleFileSelect(file) {
        if (!file) return;

        if (fileNameSpan) {
            fileNameSpan.textContent = file.name;
        }

        if (previewImage && file.type.startsWith('image/')) {
            const reader = new FileReader();
            reader.onload = function (e) {
                previewImage.src = e.target.result;
                if (previewBox) {
                    previewBox.style.display = 'flex';
                }
            };
            reader.readAsDataURL(file);
        } else if (previewBox) {
            previewBox.style.display = 'flex';
        }
    }

    if (btnRemove) {
        btnRemove.addEventListener("click", function (e) {
            e.preventDefault();
            e.stopPropagation();
            if (fileInput) fileInput.value = "";
            if (previewBox) previewBox.style.display = "none";
            if (previewImage) previewImage.src = "";
            if (fileNameSpan) fileNameSpan.textContent = "";
        });
    }

    // ==========================================
    // 6. SOPHISTICATED AMBIENT GOVTECH CANVAS ENGINE (LOW OPACITY, NO SQUARES)
    // ==========================================
    const canvas = document.getElementById("govCanvas") || document.getElementById("lusionCanvas");
    if (canvas && !window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
        const ctx = canvas.getContext("2d");
        let width = canvas.width = window.innerWidth;
        let height = canvas.height = window.innerHeight;

        window.addEventListener("resize", () => {
            width = canvas.width = window.innerWidth;
            height = canvas.height = window.innerHeight;
        });

        class GovParticle {
            constructor() {
                this.reset();
            }

            reset() {
                this.x = Math.random() * width;
                this.y = Math.random() * height;
                this.vx = (Math.random() - 0.5) * 0.3; // Gentle Nexterra drift
                this.vy = (Math.random() - 0.5) * 0.3;
                this.radius = Math.random() * 2.2 + 1;
                this.color = Math.random() > 0.5 ? "rgba(74, 222, 128, " : "rgba(110, 231, 183, ";
                this.alpha = Math.random() * 0.3 + 0.15;
            }

            update() {
                this.x += this.vx;
                this.y += this.vy;

                if (this.x < 0 || this.x > width) this.vx *= -1;
                if (this.y < 0 || this.y > height) this.vy *= -1;
            }

            draw() {
                ctx.beginPath();
                ctx.arc(this.x, this.y, this.radius, 0, Math.PI * 2);
                ctx.fillStyle = this.color + this.alpha + ")";
                ctx.fill();
            }
        }

        const particles = Array.from({ length: 48 }, () => new GovParticle());

        function animateGovBackground() {
            ctx.clearRect(0, 0, width, height);

            for (let i = 0; i < particles.length; i++) {
                particles[i].update();
                particles[i].draw();

                for (let j = i + 1; j < particles.length; j++) {
                    const dx = particles[i].x - particles[j].x;
                    const dy = particles[i].y - particles[j].y;
                    const dist = Math.sqrt(dx * dx + dy * dy);

                    if (dist < 120) {
                        ctx.beginPath();
                        ctx.moveTo(particles[i].x, particles[i].y);
                        ctx.lineTo(particles[j].x, particles[j].y);
                        const alpha = (1 - dist / 120) * 0.15;
                        ctx.strokeStyle = "rgba(74, 222, 128, " + alpha + ")";
                        ctx.lineWidth = 0.6;
                        ctx.stroke();
                    }
                }
            }

            requestAnimationFrame(animateGovBackground);
        }

        animateGovBackground();
    }
});
