/*
 * script.js
 *
 * Interactivity for the VisionMed site:
 *  - IntersectionObserver reveal animations
 *  - Mobile navigation toggle
 *  - Scroll-driven video scrubbing for the homepage hero
 */

document.addEventListener('DOMContentLoaded', () => {
    // ------------------------------------------------------------------
    // Reveal-on-scroll animations
    // ------------------------------------------------------------------
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('in-view');
            }
        });
    }, { threshold: 0.15 });

    const applyDelay = (el) => {
        const raw = el.getAttribute('data-delay');
        if (!raw) return;
        const ms = Number(raw);
        if (!Number.isFinite(ms)) return;
        el.style.transitionDelay = `${ms}ms`;
    };

    document.querySelectorAll('.feature-card, .timeline-item, .capability-card, .section-content, .reveal')
        .forEach(el => {
            applyDelay(el);
            observer.observe(el);
        });

    // Smooth anchor navigation (keeps fixed nav from covering titles)
    document.querySelectorAll('a[href^="#"]').forEach(a => {
        a.addEventListener('click', (e) => {
            const id = a.getAttribute('href');
            if (!id || id === '#') return;
            const target = document.querySelector(id);
            if (!target) return;
            e.preventDefault();
            const y = target.getBoundingClientRect().top + window.pageYOffset - 84;
            window.scrollTo({ top: y, behavior: 'smooth' });
        });
    });

    // Mobile nav toggle
    const navToggle = document.querySelector('.nav-toggle');
    const navRight = document.querySelector('.nav-right');
    if (navToggle && navRight) {
        const toggle = () => {
            navRight.classList.toggle('active');
            navToggle.classList.toggle('open');
        };
        navToggle.addEventListener('click', toggle);
        navToggle.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); toggle(); }
        });
    }

    // ------------------------------------------------------------------
    // Scroll-driven video (scrollytelling hero)
    // ------------------------------------------------------------------
    document.querySelectorAll('[data-scroll-video]').forEach(initScrollVideo);
});

/**
 * Scroll-scrub a pinned video: as the user scrolls through the section,
 * the video's currentTime follows scroll progress.
 *
 * Robustness measures:
 *  - progress is lerped each animation frame for smooth scrubbing
 *  - seeks are coalesced (never issued while a previous seek is pending)
 *  - the video file is fetched into a blob in the background so scrubbing
 *    never stalls on network range-requests once loaded
 *  - the rAF loop only runs while the section is on screen
 *  - prefers-reduced-motion and video failures degrade to a static frame
 *    while the overlay copy keeps working via scroll position
 */
function initScrollVideo(section) {
    const sticky = section.querySelector('.scrolly-sticky');
    const video = section.querySelector('video');
    const steps = Array.from(section.querySelectorAll('.scrolly-step')).map(el => {
        const range = (el.getAttribute('data-step-range') || '0,1').split(',').map(Number);
        return { el, start: range[0] || 0, end: Number.isFinite(range[1]) ? range[1] : 1 };
    });
    const progressBar = section.querySelector('.scrolly-progress span');
    const hint = section.querySelector('.scrolly-hint');
    if (!sticky || !video) return;

    const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const fallbackDuration = Number(section.getAttribute('data-video-duration')) || 0;

    let duration = 0;          // known video duration in seconds
    let target = 0;            // scroll progress we want to display [0..1]
    let current = 0;           // lerped progress actually shown
    let rafId = null;
    let inView = false;
    let videoUsable = false;
    let lastAppliedTime = -1;

    // --- video readiness -------------------------------------------------
    video.muted = true; // required for programmatic control on mobile
    video.setAttribute('muted', '');
    video.setAttribute('playsinline', '');

    let blobFetched = false;

    function onMetadata() {
        duration = video.duration && Number.isFinite(video.duration) ? video.duration : fallbackDuration;
        videoUsable = duration > 0 && !reducedMotion;
        applyFrame(true);
        fetchIntoBlob();
    }
    if (video.readyState >= 1) {
        onMetadata();
    } else {
        video.addEventListener('loadedmetadata', onMetadata, { once: true });
    }

    function markUnusable() {
        videoUsable = false;
        section.classList.add('scrolly-no-video');
    }
    // A failing src attribute errors on the <video>; exhausting <source>
    // children errors on the last <source> instead — listen to both.
    video.addEventListener('error', markUnusable);
    const sources = video.querySelectorAll('source');
    if (sources.length) {
        sources[sources.length - 1].addEventListener('error', markUnusable);
    }

    // Once we know which source the browser chose, fetch that file into a
    // blob so every subsequent seek is served from memory, never network.
    // Falls back silently to the streaming src on any failure.
    function fetchIntoBlob() {
        if (blobFetched || reducedMotion) return;
        const src = video.currentSrc || video.src || section.getAttribute('data-video-src');
        if (!src || src.indexOf('blob:') === 0) return;
        if (!(window.fetch && window.URL && URL.createObjectURL)) return;
        blobFetched = true;
        fetch(src)
            .then(r => (r.ok ? r.blob() : Promise.reject(new Error('HTTP ' + r.status))))
            .then(blob => {
                const url = URL.createObjectURL(blob);
                const keepTime = video.currentTime;
                video.addEventListener('loadedmetadata', () => {
                    duration = video.duration && Number.isFinite(video.duration) ? video.duration : fallbackDuration;
                    videoUsable = duration > 0 && !reducedMotion;
                    lastAppliedTime = -1;
                    try { video.currentTime = keepTime; } catch (e) { /* ignore */ }
                    applyFrame(true);
                }, { once: true });
                video.src = url; // overrides <source> children
                video.load();
            })
            .catch(() => { /* keep streaming src */ });
    }

    // --- scroll progress -------------------------------------------------
    function computeTarget() {
        const rect = section.getBoundingClientRect();
        const scrollable = section.offsetHeight - window.innerHeight;
        if (scrollable <= 0) { target = 0; return; }
        target = Math.min(1, Math.max(0, -rect.top / scrollable));
    }

    // --- rendering -------------------------------------------------------
    function applySeek(t) {
        if (!videoUsable || duration <= 0) return;
        // Never queue seeks on top of an in-flight one; the rAF loop retries.
        if (video.seeking) return;
        const wanted = Math.min(duration - 0.03, Math.max(0, t * duration));
        // Skip sub-frame updates (video is 30fps → half-frame threshold).
        if (Math.abs(wanted - lastAppliedTime) < 1 / 60) return;
        lastAppliedTime = wanted;
        try {
            if (typeof video.fastSeek === 'function') {
                video.fastSeek(wanted); // every frame is a keyframe, so fastSeek is exact
            } else {
                video.currentTime = wanted;
            }
        } catch (e) { /* ignore transient seek errors */ }
    }

    function applyOverlays(t) {
        steps.forEach(({ el, start, end }) => {
            const active = (t >= start && t < end) || (end >= 1 && t >= start);
            el.classList.toggle('active', active);
        });
        if (progressBar) progressBar.style.height = (t * 100).toFixed(2) + '%';
        if (hint) hint.classList.toggle('hidden', t > 0.03);
    }

    function applyFrame(force) {
        if (force) current = target;
        applySeek(current);
        applyOverlays(current);
    }

    function tick() {
        rafId = null;
        computeTarget();
        // Exponential smoothing toward the scroll position.
        const delta = target - current;
        if (Math.abs(delta) > 0.0004) {
            current += delta * 0.18;
        } else {
            current = target;
        }
        applyFrame(false);
        if (inView) rafId = requestAnimationFrame(tick);
    }

    function start() {
        if (rafId === null) rafId = requestAnimationFrame(tick);
    }

    // Only animate while the section is on screen.
    const vis = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            inView = entry.isIntersecting;
            if (inView) {
                start();
            } else if (rafId !== null) {
                cancelAnimationFrame(rafId);
                rafId = null;
            }
        });
    }, { rootMargin: '100px 0px' });
    vis.observe(section);

    window.addEventListener('scroll', () => { if (inView) start(); }, { passive: true });
    window.addEventListener('resize', () => { computeTarget(); applyFrame(true); }, { passive: true });
    window.addEventListener('orientationchange', () => { computeTarget(); applyFrame(true); });

    // Initial state
    computeTarget();
    current = target;
    applyOverlays(current);
}
