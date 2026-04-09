/* ============================================
   Oster Master Series — App Logic
   GSAP + ScrollTrigger + Lenis + Canvas Renderer
   ============================================ */

(function () {
  "use strict";

  // ---- Constants ----
  const FRAME_COUNT = 121;
  const FRAME_SPEED = 1.0;
  const IMAGE_SCALE = 0.85;
  const IMAGE_OFFSET_X = 0.17; // shift image right by 17% of canvas width

  // ---- DOM Elements ----
  const loader = document.getElementById("loader");
  const loaderBar = document.getElementById("loader-bar");
  const loaderPercent = document.getElementById("loader-percent");
  const heroSection = document.querySelector(".hero-standalone");
  const canvasWrap = document.querySelector(".canvas-wrap");
  const canvas = document.getElementById("canvas");
  const ctx = canvas.getContext("2d");
  const scrollContainer = document.getElementById("scroll-container");
  const darkOverlay = document.getElementById("dark-overlay");

  // ---- State ----
  const frames = [];
  let currentFrame = -1;
  let bgColor = "#000000";
  let allLoaded = false;

  // ============================================
  // 1. Lenis Smooth Scroll
  // ============================================
  const lenis = new Lenis({
    duration: 1.2,
    easing: (t) => Math.min(1, 1.001 - Math.pow(2, -10 * t)),
    smoothWheel: true,
  });
  lenis.on("scroll", ScrollTrigger.update);
  gsap.ticker.add((time) => lenis.raf(time * 1000));
  gsap.ticker.lagSmoothing(0);

  // ============================================
  // 2. Canvas Setup
  // ============================================
  function resizeCanvas() {
    const dpr = window.devicePixelRatio || 1;
    canvas.width = window.innerWidth * dpr;
    canvas.height = window.innerHeight * dpr;
    canvas.style.width = window.innerWidth + "px";
    canvas.style.height = window.innerHeight + "px";
    ctx.scale(dpr, dpr);
    if (frames[currentFrame]) drawFrame(currentFrame);
  }
  window.addEventListener("resize", resizeCanvas);
  resizeCanvas();

  // ============================================
  // 3. Canvas Renderer — Right-Offset Padded Cover
  // ============================================
  function sampleBgColor(img) {
    const tmp = document.createElement("canvas");
    tmp.width = img.naturalWidth;
    tmp.height = img.naturalHeight;
    const tctx = tmp.getContext("2d");
    tctx.drawImage(img, 0, 0);
    const corners = [
      tctx.getImageData(2, 2, 1, 1).data,
      tctx.getImageData(img.naturalWidth - 3, 2, 1, 1).data,
      tctx.getImageData(2, img.naturalHeight - 3, 1, 1).data,
      tctx.getImageData(img.naturalWidth - 3, img.naturalHeight - 3, 1, 1).data,
    ];
    const avg = corners.reduce(
      (acc, c) => [acc[0] + c[0], acc[1] + c[1], acc[2] + c[2]],
      [0, 0, 0]
    );
    return `rgb(${Math.round(avg[0] / 4)},${Math.round(avg[1] / 4)},${Math.round(avg[2] / 4)})`;
  }

  function drawFrame(index) {
    const img = frames[index];
    if (!img) return;
    const cw = window.innerWidth;
    const ch = window.innerHeight;
    const iw = img.naturalWidth;
    const ih = img.naturalHeight;
    const scale = Math.max(cw / iw, ch / ih) * IMAGE_SCALE;
    const dw = iw * scale;
    const dh = ih * scale;
    // Offset image to the right so product sits in right 2/3
    const dx = (cw - dw) / 2 + cw * IMAGE_OFFSET_X;
    const dy = (ch - dh) / 2;

    ctx.fillStyle = bgColor;
    ctx.fillRect(0, 0, cw, ch);
    ctx.drawImage(img, dx, dy, dw, dh);
  }

  // ============================================
  // 4. Frame Preloader (Two-Phase)
  // ============================================
  function framePath(i) {
    return "frames/frame_" + String(i).padStart(4, "0") + ".webp";
  }

  function loadImage(index) {
    return new Promise((resolve) => {
      const img = new Image();
      img.onload = () => {
        frames[index] = img;
        // Sample bg color periodically
        if (index % 20 === 0) bgColor = sampleBgColor(img);
        resolve(img);
      };
      img.onerror = () => resolve(null);
      img.src = framePath(index);
    });
  }

  function updateLoader(loaded, total) {
    const pct = Math.round((loaded / total) * 100);
    loaderBar.style.width = pct + "%";
    loaderPercent.textContent = pct + "%";
  }

  async function preloadFrames() {
    let loaded = 0;

    // Phase 1: first 10 frames
    for (let i = 1; i <= Math.min(10, FRAME_COUNT); i++) {
      await loadImage(i);
      loaded++;
      updateLoader(loaded, FRAME_COUNT);
    }

    // Draw first frame immediately
    currentFrame = 1;
    drawFrame(1);

    // Phase 2: remaining frames in parallel batches
    const batchSize = 8;
    for (let start = 11; start <= FRAME_COUNT; start += batchSize) {
      const batch = [];
      for (let i = start; i < start + batchSize && i <= FRAME_COUNT; i++) {
        batch.push(loadImage(i));
      }
      await Promise.all(batch);
      loaded += batch.length;
      updateLoader(loaded, FRAME_COUNT);
    }

    allLoaded = true;
    loader.classList.add("hidden");
    initAnimations();
  }

  // ============================================
  // 5. Hero Word Stagger Animation
  // ============================================
  function animateHeroWords() {
    const words = document.querySelectorAll(".hero-heading .word");
    gsap.to(words, {
      opacity: 1,
      y: 0,
      duration: 1.0,
      stagger: 0.15,
      ease: "power3.out",
      delay: 0.3,
    });
  }

  // ============================================
  // 6. Circle-Wipe Hero Reveal
  // ============================================
  function initHeroTransition() {
    ScrollTrigger.create({
      trigger: scrollContainer,
      start: "top top",
      end: "bottom bottom",
      scrub: true,
      onUpdate: (self) => {
        const p = self.progress;
        // Hero fades out rapidly
        heroSection.style.opacity = Math.max(0, 1 - p * 15);
        // Canvas reveals via expanding circle
        const wipeProgress = Math.min(1, Math.max(0, (p - 0.005) / 0.06));
        const radius = wipeProgress * 75;
        if (wipeProgress >= 1) {
          canvasWrap.style.clipPath = "none";
        } else {
          canvasWrap.style.clipPath = `circle(${radius}% at 50% 50%)`;
        }
      },
    });
  }

  // ============================================
  // 7. Scroll-to-Frame Binding
  // ============================================
  function initFrameScroll() {
    ScrollTrigger.create({
      trigger: scrollContainer,
      start: "top top",
      end: "bottom bottom",
      scrub: true,
      onUpdate: (self) => {
        const accelerated = Math.min(self.progress * FRAME_SPEED, 1);
        const index = Math.max(
          1,
          Math.min(Math.floor(accelerated * FRAME_COUNT) + 1, FRAME_COUNT)
        );
        if (index !== currentFrame && frames[index]) {
          currentFrame = index;
          requestAnimationFrame(() => drawFrame(currentFrame));
        }
      },
    });
  }

  // ============================================
  // 8. Section Animation System
  // ============================================
  function positionSections() {
    const sections = document.querySelectorAll(".scroll-section");
    sections.forEach((section) => {
      const enter = parseFloat(section.dataset.enter) / 100;
      const leave = parseFloat(section.dataset.leave) / 100;
      const midpoint = (enter + leave) / 2;
      section.style.top = midpoint * 100 + "%";
      section.style.transform = "translateY(-50%)";
    });
  }

  function setupSectionAnimation(section) {
    const type = section.dataset.animation;
    const persist = section.dataset.persist === "true";
    const enter = parseFloat(section.dataset.enter) / 100;
    const leave = parseFloat(section.dataset.leave) / 100;
    const children = section.querySelectorAll(
      ".section-label, .section-heading, .section-body, .section-note, .cta-button, .stat"
    );

    const tl = gsap.timeline({ paused: true });

    switch (type) {
      case "fade-up":
        tl.from(children, {
          y: 50,
          opacity: 0,
          stagger: 0.12,
          duration: 0.9,
          ease: "power3.out",
        });
        break;
      case "slide-left":
        tl.from(children, {
          x: -80,
          opacity: 0,
          stagger: 0.14,
          duration: 0.9,
          ease: "power3.out",
        });
        break;
      case "slide-right":
        tl.from(children, {
          x: 80,
          opacity: 0,
          stagger: 0.14,
          duration: 0.9,
          ease: "power3.out",
        });
        break;
      case "scale-up":
        tl.from(children, {
          scale: 0.85,
          opacity: 0,
          stagger: 0.12,
          duration: 1.0,
          ease: "power2.out",
        });
        break;
      case "rotate-in":
        tl.from(children, {
          y: 40,
          rotation: 3,
          opacity: 0,
          stagger: 0.1,
          duration: 0.9,
          ease: "power3.out",
        });
        break;
      case "stagger-up":
        tl.from(children, {
          y: 60,
          opacity: 0,
          stagger: 0.15,
          duration: 0.8,
          ease: "power3.out",
        });
        break;
      case "clip-reveal":
        tl.from(children, {
          clipPath: "inset(100% 0 0 0)",
          opacity: 0,
          stagger: 0.15,
          duration: 1.2,
          ease: "power4.inOut",
        });
        break;
    }

    let hasPlayed = false;

    ScrollTrigger.create({
      trigger: scrollContainer,
      start: "top top",
      end: "bottom bottom",
      scrub: false,
      onUpdate: (self) => {
        const p = self.progress;
        const fadeIn = 0.02; // transition zone
        if (p >= enter - fadeIn && p <= leave + fadeIn) {
          // In range — show and play
          section.style.opacity = 1;
          if (!hasPlayed) {
            tl.play();
            hasPlayed = true;
          }
        } else if (p < enter - fadeIn) {
          // Before section
          if (!persist || !hasPlayed) {
            section.style.opacity = 0;
            tl.pause(0);
            hasPlayed = false;
          }
        } else {
          // After section
          if (persist) {
            section.style.opacity = 1;
          } else {
            section.style.opacity = 0;
            tl.pause(0);
            hasPlayed = false;
          }
        }
      },
    });
  }

  // ============================================
  // 9. Counter Animations
  // ============================================
  function initCounters() {
    document.querySelectorAll(".stat-number").forEach((el) => {
      const target = parseFloat(el.dataset.value);
      const decimals = parseInt(el.dataset.decimals || "0");
      const obj = { val: 0 };

      ScrollTrigger.create({
        trigger: scrollContainer,
        start: "top top",
        end: "bottom bottom",
        onUpdate: (self) => {
          const statsSection = el.closest(".scroll-section");
          const enter = parseFloat(statsSection.dataset.enter) / 100;
          const leave = parseFloat(statsSection.dataset.leave) / 100;
          const p = self.progress;

          if (p >= enter && p <= leave && obj.val === 0) {
            gsap.to(obj, {
              val: target,
              duration: 2,
              ease: "power1.out",
              onUpdate: () => {
                el.textContent =
                  decimals > 0 ? obj.val.toFixed(decimals) : Math.round(obj.val);
              },
            });
          } else if (p < enter && obj.val !== 0) {
            obj.val = 0;
            el.textContent = "0";
          }
        },
      });
    });
  }

  // ============================================
  // 10. Marquee Animation
  // ============================================
  function initMarquee() {
    const wrap = document.querySelector(".marquee-wrap");
    const text = wrap.querySelector(".marquee-text");
    const speed = parseFloat(wrap.dataset.scrollSpeed) || -25;

    gsap.to(text, {
      xPercent: speed,
      ease: "none",
      scrollTrigger: {
        trigger: scrollContainer,
        start: "top top",
        end: "bottom bottom",
        scrub: true,
      },
    });

    // Fade marquee in/out
    ScrollTrigger.create({
      trigger: scrollContainer,
      start: "top top",
      end: "bottom bottom",
      scrub: false,
      onUpdate: (self) => {
        const p = self.progress;
        let opacity = 0;
        if (p >= 0.20 && p <= 0.25) {
          opacity = (p - 0.20) / 0.05;
        } else if (p > 0.25 && p < 0.70) {
          opacity = 1;
        } else if (p >= 0.70 && p <= 0.75) {
          opacity = 1 - (p - 0.70) / 0.05;
        }
        wrap.style.opacity = opacity;
      },
    });
  }

  // ============================================
  // 11. Dark Overlay
  // ============================================
  function initDarkOverlay() {
    const enter = 0.67;
    const leave = 0.80;
    const fadeRange = 0.04;

    ScrollTrigger.create({
      trigger: scrollContainer,
      start: "top top",
      end: "bottom bottom",
      scrub: true,
      onUpdate: (self) => {
        const p = self.progress;
        let opacity = 0;
        if (p >= enter - fadeRange && p <= enter) {
          opacity = (p - (enter - fadeRange)) / fadeRange;
        } else if (p > enter && p < leave) {
          opacity = 0.9;
        } else if (p >= leave && p <= leave + fadeRange) {
          opacity = 0.9 * (1 - (p - leave) / fadeRange);
        }
        darkOverlay.style.opacity = opacity;
      },
    });
  }

  // ============================================
  // 12. Header Scroll Effect
  // ============================================
  function initHeaderScroll() {
    const header = document.querySelector(".site-header");
    ScrollTrigger.create({
      trigger: scrollContainer,
      start: "top top",
      end: "bottom bottom",
      onUpdate: (self) => {
        if (self.progress > 0.01) {
          header.classList.add("scrolled");
        } else {
          header.classList.remove("scrolled");
        }
      },
    });
  }

  // ============================================
  // Init All Animations (called after preload)
  // ============================================
  function initAnimations() {
    gsap.registerPlugin(ScrollTrigger);

    positionSections();
    animateHeroWords();
    initHeroTransition();
    initFrameScroll();
    initDarkOverlay();
    initMarquee();
    initHeaderScroll();
    initCounters();

    document.querySelectorAll(".scroll-section").forEach(setupSectionAnimation);
  }

  // ============================================
  // Start
  // ============================================
  gsap.registerPlugin(ScrollTrigger);
  preloadFrames();
})();
